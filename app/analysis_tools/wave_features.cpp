#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdint>
#include <fstream>
#include <filesystem>
#include <iostream>
#include <vector>

// Audit-only features. Input is the emulator's stereo 44.1 kHz PCM WAV.
// The output contains 24 normalized pitch-class energies per 46 ms frame.
static uint16_t le16(const unsigned char *p) { return p[0] | (p[1]<<8); }
static uint32_t le32(const unsigned char *p) { return le16(p) | (uint32_t(le16(p+2))<<16); }
#ifdef _WIN32
int wmain(int argc, wchar_t **argv) {
#else
int main(int argc, char **argv) {
#endif
    if (argc != 3) return 2;
    std::ifstream in(std::filesystem::path(argv[1]), std::ios::binary);
    std::vector<unsigned char> b((std::istreambuf_iterator<char>(in)), {});
    if (b.size()<44 || le32(b.data())!=0x46464952 || le32(b.data()+8)!=0x45564157) return 3;
    size_t pos=12, data=0, size=0; bool fmt=false;
    while (pos+8<=b.size()) {
        uint32_t id=le32(b.data()+pos), n=le32(b.data()+pos+4);
        if (n>b.size()-pos-8) return 4;
        if (id==0x20746d66 && n>=16) {
            const auto *p=b.data()+pos+8;
            fmt=le16(p)==1 && le16(p+2)==2 && le32(p+4)==44100 && le16(p+14)==16;
        }
        if (id==0x61746164) { data=pos+8; size=n; break; }
        pos+=8+n+(n&1);
    }
    if (!fmt || !data) return 5;
    // Cross-title comparison uses only the first 12 seconds of each capture.
    size = std::min(size, size_t(44100)*4*12);
    std::vector<double> x;
    for (size_t i=0; i+15<size; i+=16) {
        double s=0;
        for (int j=0;j<4;j++) {
            const auto *p=b.data()+data+i+4*j;
            s+=int16_t(le16(p))+int16_t(le16(p+2));
        }
        x.push_back(s/8.0);
    }
    constexpr int N=1024, H=512;
    std::vector<double> win(N); for (int i=0;i<N;i++) win[i]=0.5-0.5*std::cos(2*3.141592653589793*i/(N-1));
    std::vector<int> pc(N/2+1,-1);
    for (int k=5;k<=N/2;k++) {
        double f=k*11025.0/N;
        int note=int(std::lround(69+12*std::log2(f/440.0)));
        pc[k]=(note%12+12)%12;
    }
    std::ofstream out(std::filesystem::path(argv[2]),std::ios::binary);
    std::vector<std::complex<double>> a(N);
    for (size_t t=0;t+N<=x.size();t+=H) {
        for(int i=0;i<N;i++) a[i]=x[t+i]*win[i];
        for(int i=1,j=0;i<N;i++) { int bit=N>>1; for(;j&bit;bit>>=1) j^=bit; j^=bit; if(i<j) std::swap(a[i],a[j]); }
        for(int len=2;len<=N;len<<=1) {
            auto root=std::polar(1.0,-2*3.141592653589793/len);
            for(int i=0;i<N;i+=len) { std::complex<double> w=1; for(int j=0;j<len/2;j++) {
                auto u=a[i+j], v=a[i+j+len/2]*w; a[i+j]=u+v; a[i+j+len/2]=u-v; w*=root;
            }}
        }
        double c[24]={};
        for(int k=5;k<=N/2;k++) if(pc[k]>=0) {
            double e=std::abs(a[k]);
            c[pc[k]+(k>=48?12:0)]+=e;
        }
        for(int group=0;group<2;group++) {
            double sum=0; for(int k=0;k<12;k++) sum+=c[group*12+k]*c[group*12+k];
            sum=std::sqrt(sum);
            for(int k=0;k<12;k++) { unsigned char v=sum>1e-9?static_cast<unsigned char>(std::min(255.0,255*c[group*12+k]/sum)):0; out.put(char(v)); }
        }
    }
    return out?0:6;
}
