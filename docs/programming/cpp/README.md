## Imports

- `fstream` - std:: `ifstream`
- `sstream` - std:: `ostringstream`

## Examples

### Read file line by line

```cpp
#include <fstream>
#include <iostream>
#include <string>

using namespace std;

int main() {

    std::ifstream file("example.txt");
    while (!file.is_open()) {
        std::cerr << "Failed to open file." << endl;
        return 1;
    }

    std::string line;
    while (std::getline(file, line)) {
        std::cout << line << endl;
    }

    return 0;
}
```

### Read entire file at once

```cpp
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

using namespace std;

int main(int argc, char* argv[]) {

    if (argc < 2) {
        std::cerr << "Error: Usage " << argv[0] << " <file_path>" << endl;
        return 1;
    }

    std::ifstream file(argv[1]);
    while (!file.is_open()) {
        std::cerr << "Failed to open file." << endl;
        return 1;
    }

    std::ostringstream buffer;
    buffer << file.rdbuf();
    std::string content = buffer.str();

    std::cout << content << endl;

}

```
