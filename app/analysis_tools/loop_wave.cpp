#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <filesystem>
#include <cwchar>
#include <iostream>
#include <vector>

static uint16_t u16(const unsigned char *p){return p[0]|(p[1]<<8);}
static uint32_t u32(const unsigned char *p){return u16(p)|(uint32_t(u16(p+2))<<16);}
struct Hit { int lag; double score; };
static double correlation(const std::vector<float>& x,int start,int lag,int n,int stride) {
    double ab=0,aa=0,bb=0;
    for(int i=0;i<n;i+=stride){double a=x[start+i],b=x[start+lag+i]; ab+=a*b; aa+=a*a; bb+=b*b;}
    return aa>1e7 && bb>1e7 ? ab/std::sqrt(aa*bb) : 0;
}
#ifdef _WIN32
int wmain(int argc,wchar_t **argv){
#else
int main(int argc,char **argv){
#endif
    if(argc!=4) return 2;
#ifdef _WIN32
    int begin=std::wcstol(argv[2],nullptr,10),end=std::wcstol(argv[3],nullptr,10),period=end-begin;
#else
    int begin=std::atoi(argv[2]),end=std::atoi(argv[3]),period=end-begin;
#endif
    if(begin<0||period<4410) return 3;
    std::ifstream f(std::filesystem::path(argv[1]),std::ios::binary);
    std::vector<unsigned char>b((std::istreambuf_iterator<char>(f)),{});
    if(b.size()<44||u32(b.data())!=0x46464952||u32(b.data()+8)!=0x45564157)return 4;
    size_t pos=12,data=0,size=0; bool fmt=false;
    while(pos+8<=b.size()){
        uint32_t id=u32(b.data()+pos),n=u32(b.data()+pos+4); if(n>b.size()-pos-8)return 5;
        if(id==0x20746d66 && n>=16){auto p=b.data()+pos+8;fmt=u16(p)==1&&u16(p+2)==2&&u32(p+4)==44100&&u16(p+14)==16;}
        if(id==0x61746164){data=pos+8;size=n;break;} pos+=8+n+(n&1);
    }
    if(!fmt||!data)return 6;
    std::vector<float>x; x.reserve(size/4);
    for(size_t i=0;i+3<size;i+=4){auto p=b.data()+data+i;x.push_back((int16_t(u16(p))+int16_t(u16(p+2)))*0.5f);}
    // Each window is independently searched near the event-derived period.
    // A high score alone is insufficient. The caller checks agreement of lags.
    // The caller already has a traced output position. Only lags within
    // 25 ms can qualify as corroboration.
    const int n=13230, radius=1104;
    std::cout<<"["; bool first=true;
    for(double sec:{0.25,0.9,1.7,2.6,4.0,7.0,11.0}){
        int start=begin+int(sec*44100); int lo=std::max(1,period-radius),hi=std::min(period+radius,int(x.size())-start-n-1);
        if(start<0||hi<lo)continue;
        std::vector<Hit> top;
        for(int lag=lo;lag<=hi;lag+=4){
            double score=correlation(x,start,lag,n,32);
            if(top.size()<24||score>top.back().score){
                top.push_back({lag,score});std::sort(top.begin(),top.end(),[](Hit a,Hit b){return a.score>b.score;});
                if(top.size()>24)top.pop_back();
            }
        }
        Hit best{0,-1};
        for(auto h:top)for(int lag=std::max(lo,h.lag-4);lag<=std::min(hi,h.lag+4);lag++){
            double s=correlation(x,start,lag,n,2);if(s>best.score)best={lag,s};
        }
        if(!first)std::cout<<",";first=false;
        std::cout<<"{\"window_sec\":"<<sec<<",\"lag\":"<<best.lag<<",\"correlation\":"<<best.score<<"}";
    }
    std::cout<<"]\n";return 0;
}
