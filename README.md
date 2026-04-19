# dsize

A simple, recursive directory size analyzer with a tree-like output, written in Python.

## Features
- **Tree-like Visualization**: Displays directory structure with hierarchical connectors.
- **Detailed Stats**: Shows total directories, files, and cumulative size for each branch.
- **Depth Control**: Use the `--level` flag to limit how deep the summary goes.
- **Colorized Output**: Highlighting for better readability in the terminal.
- **Standalone Binary**: Can be compiled into a single executable for easy distribution.

## Usage

### Running with Python
```bash
python3 dsize.py [directory] [-l LEVEL]
```
- `directory`: The path to analyze (defaults to `.`).
- `-l`, `--level`: Show per-directory summaries down to level N (default is 0, root only).

### Example
```bash
python3 dsize.py /path/to/project -l 2
```

## Building
You can compile `dsize` into a standalone binary using the provided Nuitka build script:

```bash
./linux_build_with_nuitka.sh
```

This will produce a single executable named `dsize` inside the `linux-build/` directory that can be run on any system with compatible architecture without requiring Python or dependencies installed.

## Dependencies
- **Runtime**: Python 3.x (Standard Library only).
- **Build**: Nuitka (see `requirements.txt`).
