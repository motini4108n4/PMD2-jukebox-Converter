#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cwchar>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <vector>

// Probe correlation on both sides of an event-derived loop start.
// Statistics only. A transition is approximate and may be ambiguous.
static uint16_t u16(const unsigned char *p) { return p[0] | (p[1] << 8); }
static uint32_t u32(const unsigned char *p) { return u16(p) | (uint32_t(u16(p+2)) << 16); }
static double corr(const std::vector<float>& x, int a, int lag, int n) {
    double ab=0, aa=0, bb=0;
    for(int i=0;i<n;i+=8) { double u=x[a+i], v=x[a+lag+i]; ab+=u*v; aa+=u*u; bb+=v*v; }
    return aa>1e7 && bb>1e7 ? ab/std::sqrt(aa*bb) : 0;
}
#ifdef _WIN32
int wmain(int argc, wchar_t **argv) {
    if(argc!=4) return 2;
    int start=std::wcstol(argv[2],nullptr,10), lag=std::wcstol(argv[3],nullptr,10);
#else
int main(int argc, char **argv) {
    if(argc!=4) return 2;
    int start=std::atoi(argv[2]), lag=std::atoi(argv[3]);
#endif
    std::ifstream in(std::filesystem::path(argv[1]),std::ios::binary);
    std::vector<unsigned char> b((std::istreambuf_iterator<char>(in)),{});
    if(b.size()<44 || u32(b.data())!=0x46464952 || u32(b.data()+8)!=0x45564157) return 3;
    size_t pos=12, data=0, size=0; bool fmt=false;
    while(pos+8<=b.size()) {
        uint32_t id=u32(b.data()+pos), n=u32(b.data()+pos+4);
        if(n>b.size()-pos-8) return 4;
        if(id==0x20746d66 && n>=16) { auto p=b.data()+pos+8;
            fmt=u16(p)==1 && u16(p+2)==2 && u32(p+4)==44100 && u16(p+14)==16; }
        if(id==0x61746164) { data=pos+8; size=n; break; }
        pos+=8+n+(n&1);
    }
    if(!fmt || !data || start<0 || lag<=0) return 5;
    std::vector<float> x; x.reserve(size/4);
    for(size_t i=0;i+3<size;i+=4) { auto p=b.data()+data+i;
        x.push_back((int16_t(u16(p))+int16_t(u16(p+2)))*.5f); }
    constexpr int window=6615, step=2205;
    std::cout << "["; bool first=true;
    for(int off=-88200;off<=88200;off+=step) {
        int a=start+off;
        if(a<0 || int64_t(a)+lag+window>=int64_t(x.size())) continue;
        double best=-1; int bestlag=lag;
        for(int delta=-8;delta<=8;delta++) {
            if(lag+delta<=0 || int64_t(a)+lag+delta+window>=int64_t(x.size())) continue;
            double v=corr(x,a,lag+delta,window);
            if(v>best) { best=v; bestlag=lag+delta; }
        }
        if(!first) std::cout << ","; first=false;
        std::cout << "{\"offset_samples\":" << off << ",\"lag\":" << bestlag
                  << ",\"correlation\":" << best << "}";
    }
    std::cout << "]\n";
    return 0;
}
