CXX = g++
OPTIMIZATION_DEBUG = -O3 -g
OPTIONS = -std=c++11

LDLIBS = -O3
COMPILER_OPTIONS =
COMPILER_OPTIONS += $(OPTIONS)
COMPILER_OPTIONS += $(OPTIMIZATION_DEBUG)

LINKER_OPTIONS = $(LDLIBS)

# Directories
SRC_DIR = src/cpp
THIRD_PARTY_DIR = $(SRC_DIR)/third_party
COUNTER_DIR = $(SRC_DIR)/ngram_counter
BIN_DIR = bin
BUILD_DIR = build

###############################################################################

.PHONY: all clean distclean

all: $(BIN_DIR) $(BUILD_DIR) ng-count ng-count-weighted ng-count-penalties

$(BIN_DIR):
	mkdir -p $(BIN_DIR)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

###############################################################################
# N-gram counter (basic)

ONAMES_NGCOUNT = count anyoption
OFILES_NGCOUNT = $(addprefix $(BUILD_DIR)/, $(addsuffix .o, $(ONAMES_NGCOUNT)))

ng-count: $(OFILES_NGCOUNT)
	$(CXX) $(OFILES_NGCOUNT) -o $(BIN_DIR)/$@ $(LINKER_OPTIONS)

$(BUILD_DIR)/count.o: $(COUNTER_DIR)/count.cpp
	$(CXX) -c -o $@ $< $(COMPILER_OPTIONS) -I$(THIRD_PARTY_DIR)

$(BUILD_DIR)/anyoption.o: $(THIRD_PARTY_DIR)/anyoption.cpp $(THIRD_PARTY_DIR)/anyoption.h
	$(CXX) -c -o $@ $< $(COMPILER_OPTIONS)

###############################################################################
# N-gram counter (weighted)

ONAMES_WEIGHTED = count_weighted anyoption
OFILES_WEIGHTED = $(addprefix $(BUILD_DIR)/, $(addsuffix .o, $(ONAMES_WEIGHTED)))

ng-count-weighted: $(OFILES_WEIGHTED)
	$(CXX) $(OFILES_WEIGHTED) -o $(BIN_DIR)/$@ $(LINKER_OPTIONS)

$(BUILD_DIR)/count_weighted.o: $(COUNTER_DIR)/count_weighted.cpp
	$(CXX) -c -o $@ $< $(COMPILER_OPTIONS) -I$(THIRD_PARTY_DIR)

###############################################################################
# N-gram counter (with penalties)

ONAMES_PENALTIES = count_penalties anyoption
OFILES_PENALTIES = $(addprefix $(BUILD_DIR)/, $(addsuffix .o, $(ONAMES_PENALTIES)))

ng-count-penalties: $(OFILES_PENALTIES)
	$(CXX) $(OFILES_PENALTIES) -o $(BIN_DIR)/$@ $(LINKER_OPTIONS)

$(BUILD_DIR)/count_penalties.o: $(COUNTER_DIR)/count_penalties.cpp
	$(CXX) -c -o $@ $< $(COMPILER_OPTIONS) -I$(THIRD_PARTY_DIR)

###############################################################################

.PHONY: clean distclean install test

clean:
	rm -rf $(BUILD_DIR)

distclean: clean
	rm -rf $(BIN_DIR)

install: all
	@echo "Installing binaries to /usr/local/bin (may require sudo)"
	install -m 755 $(BIN_DIR)/ng-count /usr/local/bin/
	install -m 755 $(BIN_DIR)/ng-count-weighted /usr/local/bin/
	install -m 755 $(BIN_DIR)/ng-count-penalties /usr/local/bin/

test:
	python -m pytest tests/

help:
	@echo "NewLM Makefile"
	@echo ""
	@echo "Targets:"
	@echo "  all                 Build all C++ components (default)"
	@echo "  ng-count            Build basic n-gram counter"
	@echo "  ng-count-weighted   Build weighted n-gram counter"
	@echo "  ng-count-penalties  Build penalty-based n-gram counter"
	@echo "  clean               Remove build artifacts"
	@echo "  distclean           Remove build artifacts and binaries"
	@echo "  install             Install binaries to /usr/local/bin"
	@echo "  test                Run Python tests"
	@echo "  help                Show this help message"
