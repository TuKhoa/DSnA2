#include "algorithms.hpp"
#include "io_utils.hpp"

#include <iostream>
#include <string>

namespace {

void print_usage() {
    std::cout << "Cach dung:\n"
              << "  TSP_Project.exe --test       : Chay bo kiem thu tinh dung\n"
              << "  TSP_Project.exe --benchmark  : Chay thuc nghiem va xuat CSV tho\n";
}

// [TV2] Ham benchmark doc cac file trong data/ va xuat results/raw_results.csv
int run_benchmark() {
    std::cout << "[BENCHMARK] TV2 hoan thien luong doc data/*.tsp va ghi results/raw_results.csv\n";
    // Goi y: su dung std::filesystem::directory_iterator("data") de duyet file .tsp,
    // load_tsp_file(), do thoi gian bang std::chrono::steady_clock,
    // va ghi dong ket qua bang append_raw_csv_row().
    return 0;
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc < 2) {
        print_usage();
        return 0;
    }

    std::string mode = argv[1];
    if (mode == "--test") {
        return tsp::run_correctness_tests();
    }
    if (mode == "--benchmark") {
        return run_benchmark();
    }

    print_usage();
    return 1;
}
