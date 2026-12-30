#define UNICODE
#define _UNICODE
#include <windows.h>
#include <shellapi.h>
#include <string>
#include <vector>

static std::wstring quote(const std::wstring &s) {
    std::wstring out=L"\""; unsigned slashes=0;
    for (wchar_t c:s) {
        if(c==L'\\') { ++slashes; continue; }
        if(c==L'"') { out.append(slashes*2+1,L'\\'); out+=c; }
        else { out.append(slashes,L'\\'); out+=c; }
        slashes=0;
    }
    out.append(slashes*2,L'\\'); out+=L'"'; return out;
}
int WINAPI wWinMain(HINSTANCE,HINSTANCE,PWSTR,int) {
    wchar_t path[32768];
    DWORD n=GetModuleFileNameW(nullptr,path,32768);
    if(!n || n>=32768) return 2;
    std::wstring root(path,n);
    root=root.substr(0,root.find_last_of(L"\\/"));
    int argc=0; LPWSTR *argv=CommandLineToArgvW(GetCommandLineW(),&argc);
    if(!argv) return 2;
    bool cli=argc>1 && std::wstring(argv[1])==L"--cli";
    bool test=argc>1 && std::wstring(argv[1])==L"--self-test";
    std::wstring exe=root+L"\\runtime\\"+(cli||test?L"python.exe":L"pythonw.exe");
    std::wstring command=quote(exe)+L" "+quote(root+(cli?L"\\cli.py":L"\\app.py"));
    for(int i=cli?2:1;i<argc;++i) command+=L" "+quote(argv[i]);
    LocalFree(argv);
    std::vector<wchar_t> mutableCommand(command.begin(),command.end());
    mutableCommand.push_back(0);
    STARTUPINFOW si{}; si.cb=sizeof(si); PROCESS_INFORMATION pi{};
    if (cli || test) {
        // GUI-subsystem launchers must explicitly forward redirected streams.
        HANDLE out=GetStdHandle(STD_OUTPUT_HANDLE), err=GetStdHandle(STD_ERROR_HANDLE);
        if (out && out!=INVALID_HANDLE_VALUE && err && err!=INVALID_HANDLE_VALUE) {
            si.dwFlags|=STARTF_USESTDHANDLES;
            si.hStdInput=GetStdHandle(STD_INPUT_HANDLE);
            si.hStdOutput=out; si.hStdError=err;
        }
    }
    if(!CreateProcessW(exe.c_str(),mutableCommand.data(),nullptr,nullptr,TRUE,0,nullptr,root.c_str(),&si,&pi)) {
        MessageBoxW(nullptr,L"Unable to start the bundled Python runtime.",L"PMD2-jukebox Converter",MB_OK|MB_ICONERROR);
        return 3;
    }
    WaitForSingleObject(pi.hProcess,INFINITE);
    DWORD result=1; GetExitCodeProcess(pi.hProcess,&result);
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    return (int)result;
}
