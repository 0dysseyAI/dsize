#!/usr/bin/env python3
import os
import sys
import argparse
import time

def sizeof_fmt(num, suffix='B'):
    """Format bytes to human readable string (IEC standard)."""
    for unit in ['', 'K', 'M', 'G', 'T', 'P', 'E', 'Z']:
        if abs(num) < 1024.0:
            return f"{num:3.1f} {unit}{suffix}"
        num /= 1024.0
    return f"{num:.1f}Yi{suffix}"

def get_args():
    parser = argparse.ArgumentParser(
        description="Recursive directory size with tree-like output.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('-l', '--level', type=int, default=0, help="Show per-directory summaries down to level N. Default 0 (root only).")
    parser.add_argument('directory', nargs='?', default='.', help="Directory to analyze.")
    return parser.parse_args()

def main():
    args = get_args()
    
    target_dir = os.path.abspath(args.directory)
    if not os.path.isdir(target_dir):
        print(f"Error: '{target_dir}' is not a valid directory.", file=sys.stderr)
        sys.exit(2)

    print(f"Analyzing: {target_dir}")
    print(f"Requested depth: {args.level}")
    print("=================================")

    # Stats: path -> (dirs_count, files_count, total_bytes)
    stats = {}
    # Structure: path -> list of child directory names
    children_map = {}
    
    global_files = 0
    global_bytes = 0
    last_print = 0

    try:
        # Phase 1: Collect stats (bottom-up)
        for root, dirs, files in os.walk(target_dir, topdown=False):
            
            # Local stats
            local_files_count = 0
            local_bytes = 0
            
            for f in files:
                fp = os.path.join(root, f)
                try:
                    s = os.lstat(fp).st_size
                    local_bytes += s
                    local_files_count += 1
                except OSError:
                    pass
            
            global_files += local_files_count
            global_bytes += local_bytes
            
            # Progress update
            curr_time = time.time()
            if curr_time - last_print > 0.1:
                status = f"\rScanning... Found: {global_files} files, {sizeof_fmt(global_bytes)}   "
                sys.stdout.write(f"\x1b[K{status}")
                sys.stdout.flush()
                last_print = curr_time

            # Aggregate stats from children
            accum_dirs = 1 # Self
            accum_files = local_files_count
            accum_bytes = local_bytes
            
            # Save structure for printing phase
            children_map[root] = sorted(dirs)

            for d in dirs:
                dp = os.path.join(root, d)
                if dp in stats:
                    # We don't pop here because we need it for printing phase
                    c_dirs, c_files, c_bytes = stats[dp]
                    accum_dirs += c_dirs
                    accum_files += c_files
                    accum_bytes += c_bytes
            
            stats[root] = (accum_dirs, accum_files, accum_bytes)

    except KeyboardInterrupt:
        print("\nAborted.", file=sys.stderr)
        sys.exit(1)
        
    # Clear progress line
    sys.stdout.write("\r\x1b[K")
    sys.stdout.flush()

    # Phase 2: Print Tree (Top-Down)
    
    def print_tree(current_path, prefix="", depth=0, is_last=False, is_root=False):
        if depth > args.level and not is_root:
            return

        if current_path not in stats:
            return

        t_dirs, t_files, t_bytes = stats[current_path]
        size_str = f"{(t_bytes // (1024*1024)) +1:,}".replace(",", " ")
        
        # Formatting
        if is_root:
            connector = ""
            name = current_path
        else:
            connector = "└── " if is_last else "├── "
            name = os.path.basename(current_path)

        # Colors: 1=Blue, 2=Green, 3=Red, 4=Orange(Yellow), ...
        colors = ["\033[0m", "\033[34m", "\033[36m", "\033[35m", "\033[33m", "\033[31m", "\033[32m"]
        reset = "\033[0m"
        if depth == 0:
            c = reset
        else:
            c = colors[(depth - 1) % (len(colors) - 1) + 1]

        line_prefix = prefix + connector
        
        # Output columns
        print(f"{t_dirs:7d} | {t_files:8d} | {size_str:>10}    {line_prefix}{c}{name}{reset}")

        # Recurse
        subs = children_map.get(current_path, [])
        
        # Prepare prefix for children
        if is_root:
            child_prefix = ""
        else:
            child_prefix = prefix + ("    " if is_last else "│   ")

        count = len(subs)
        for i, sub in enumerate(subs):
            sub_path = os.path.join(current_path, sub)
            is_last_child = (i == count - 1)
            print_tree(sub_path, child_prefix, depth + 1, is_last_child)

    # Print Header
    print(f"{'Dirs':>7} | {'Files':>8} | {'Size (MB)':>11} | {'Directory'}")
    print("-" * 60)
    
    print_tree(target_dir, is_root=True)

    # Final Summary
    root_stats = stats.get(target_dir, (0,0,0))
    print("-" * 60)
    print(f"Total: {root_stats[0]} directories, {root_stats[1]} files, {sizeof_fmt(root_stats[2])}")

if __name__ == "__main__":
    main()
