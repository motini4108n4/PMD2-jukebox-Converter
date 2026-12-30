#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
namespace fs=std::filesystem;
using Frame=std::array<float,24>;
struct Clip { int id; std::vector<Frame> f; };
static Clip load(const fs::path &p,int id){
    Clip c{id,{}};std::ifstream in(p,std::ios::binary);unsigned char b[24];
    while(in.read((char*)b,24)){Frame a{};for(int j=0;j<24;j++)a[j]=b[j]/255.f;c.f.push_back(a);}
    if(c.f.size()<50){c.f.clear();return c;}
    // Remove the clip's steady pitch-class profile to emphasize changes over time.
    Frame mean{};int n=0;for(size_t i=12;i<c.f.size();i++){for(int j=0;j<24;j++)mean[j]+=c.f[i][j];n++;}
    for(auto &v:mean)v/=n;
    for(auto &a:c.f){float norm=0;for(int j=0;j<24;j++){a[j]-=mean[j];norm+=a[j]*a[j];}
        norm=std::sqrt(norm);if(norm>0.03f)for(auto &v:a)v/=norm;else a.fill(0);}
    return c;
}
static float score(const Clip&a,const Clip&b){
    float best=-2;
    for(float scale:{0.95f,1.f,1.05f})for(int lag=-24;lag<=24;lag+=2){
        float sum=0;int count=0;
        for(int i=14;i<(int)a.f.size()-4;i+=4){int j=int(i*scale+lag+0.5f);
            if(j<14||j>=(int)b.f.size()-4)continue;
            float dot=0;for(int k=0;k<24;k++)dot+=a.f[i][k]*b.f[j][k];sum+=dot;count++;
        }
        if(count>=24)best=std::max(best,sum/count);
    }
    return best;
}
#ifdef _WIN32
int wmain(int argc,wchar_t**argv){
#else
int main(int argc,char**argv){
#endif
    if(argc!=3)return 2;fs::path dir=argv[1];std::vector<Clip> sky;
    for(int i=0;i<256;i++){auto c=load(dir/("sky-"+std::to_string(i)+".bin"),i);if(!c.f.empty())sky.push_back(std::move(c));}
    std::ofstream out{fs::path(argv[2])};out<<"game,id,sky_id,score,rank\n";
    for(std::string game:{"time","dark"})for(int i=0;i<256;i++){
        auto c=load(dir/(game+"-"+std::to_string(i)+".bin"),i);if(c.f.empty())continue;
        std::vector<std::pair<float,int>> ranks;for(const auto&s:sky)ranks.emplace_back(score(c,s),s.id);
        std::sort(ranks.begin(),ranks.end(),[](auto a,auto b){return a.first>b.first;});
        for(int k=0;k<(int)ranks.size();k++)out<<game<<","<<i<<","<<ranks[k].second<<","<<ranks[k].first<<","<<k+1<<"\n";
    }
    for(int i=0;i<256;i++){
        auto a=load(dir/("time-"+std::to_string(i)+".bin"),i);
        auto b=load(dir/("dark-"+std::to_string(i)+".bin"),i);
        if(!a.f.empty()&&!b.f.empty())out<<"time_dark,"<<i<<","<<i<<","<<score(a,b)<<",1\n";
    }
    return out?0:3;
}
