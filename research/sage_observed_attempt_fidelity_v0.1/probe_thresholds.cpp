// Reconstruct only the threshold registrations in the pinned FlexFringe CLI.
#include "CLI11.hpp"
#include <iostream>
#include <string>

int main(int argc, char **argv) {
    CLI::App app{"Probe threshold precedence without fitting a model"};
    int state_count = 25;
    int symbol_count = 0;
    int sink_count = 10;
    std::string tracefile;
    app.add_option("tracefile", tracefile)->required();
    app.set_config("--ini", "flexfringe.ini", "Read an ini file", false);
    app.allow_config_extras(true);
    app.add_option("--state_count", state_count);
    app.add_option("--symbol_count", symbol_count);
    app.add_option("--sinkcount", sink_count);
    CLI11_PARSE(app, argc, argv);
    std::cout << "{\"state_count\":" << state_count << ",\"symbol_count\":" << symbol_count
              << ",\"sinkcount\":" << sink_count << "}\n";
}
