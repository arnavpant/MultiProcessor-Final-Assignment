# Compiler settings
CXX = g++
CXXFLAGS = -std=c++17 -fopenmp -O3 -Wall -Wextra
LDFLAGS = -fopenmp

# Target executable
TARGET = stack_benchmark

# Source files
SOURCES = src/main.cpp
HEADERS = src/LockStack.h src/LockFreeStack.h

# Object files
OBJECTS = $(SOURCES:.cpp=.o)

# Default target
all: $(TARGET)

# Build the executable
$(TARGET): $(OBJECTS)
	$(CXX) $(OBJECTS) -o $(TARGET) $(LDFLAGS)

# Compile source files
%.o: %.cpp $(HEADERS)
	$(CXX) $(CXXFLAGS) -c $< -o $@

# Run correctness tests only
run-correctness: $(TARGET)
	./$(TARGET) --correctness

# Run performance benchmarks only
run-performance: $(TARGET)
	./$(TARGET) --performance

# Run all tests
run-all: $(TARGET)
	./$(TARGET)

# Clean build artifacts
clean:
	rm -f $(OBJECTS) $(TARGET) results.csv

# Phony targets
.PHONY: all clean run-correctness run-performance run-all
