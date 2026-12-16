#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <windows.h>
#include <io.h>
#include "functions.h"
#include "workloads_lib.h"

int main(int argc, char **argv) {
    if (argc < 2) return 1;
    FILE *f = fopen(argv[1], "r+b");
    if (!f) return 1;
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    fseek(f, 0, SEEK_SET);
    HANDLE h_file = (HANDLE)_get_osfhandle(_fileno(f));
    HANDLE h_map = CreateFileMappingA(h_file, NULL, PAGE_READWRITE, 0, size, NULL);
    if (!h_map) return 1;
    uint8_t *base = (uint8_t*)MapViewOfFile(h_map, FILE_MAP_ALL_ACCESS, 0, 0, size);
    if (!base) return 1;
    Command *cmd = (Command*)(base + OFFSET_CMD);
    Response *resp = (Response*)(base + OFFSET_RESP);
    HANDLE h_worker = OpenEventA(SYNCHRONIZE | EVENT_MODIFY_STATE, FALSE, "Global\\HybridWorkerEvent");
    HANDLE h_done = OpenEventA(SYNCHRONIZE | EVENT_MODIFY_STATE, FALSE, "Global\\HybridDoneEvent");
    if (!h_worker || !h_done) return 1;
    printf("worker: aguardando comandos...\n");
    while (1) {
        if (WaitForSingleObject(h_worker, INFINITE) != WAIT_OBJECT_0) break;
        int32_t func_id = cmd->func_id;
        if (func_id == 0) { SetEvent(h_done); break; }
        
        uint64_t cs = 0;
        int32_t status = 0;
        if (func_id == FUNC_PTR_HEAVY) {
            cs = run_ptr_heavy(cmd->param1, cmd->param2, cmd->param3, cmd->param4);
        } else if (func_id == FUNC_MEM_BOUND) {
            cs = run_mem_bound(cmd->param1, cmd->param4);
        } else if (func_id == FUNC_STREAMING) {
            cs = run_streaming(cmd->param1, cmd->param4);
        } else {
            status = 1;
        }
        resp->checksum = cs;
        resp->status = status;
        resp->tempo_interno = 0;
        SetEvent(h_done);
    }
    UnmapViewOfFile(base);
    CloseHandle(h_map);
    CloseHandle(h_worker);
    CloseHandle(h_done);
    fclose(f);
    return 0;
}
