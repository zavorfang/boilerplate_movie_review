import sys
import io
import os
import shutil
import argparse

# Enforce UTF-8 encoding for standard output and error to prevent UnicodeEncodeErrors on Windows consoles
if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding != "utf-8":
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

def parse_args():
    parser = argparse.ArgumentParser(
        description="Initialize a new movie analysis project from the boilerplate template."
    )
    parser.add_argument(
        "target_dir",
        help="Absolute or relative path to the new project directory."
    )
    parser.add_argument(
        "--title",
        help="Title of the film/franchise (e.g., 'Avatar')."
    )
    parser.add_argument(
        "--goal",
        help="Specific goal of the analysis (e.g., 'Produce a definitive tier list video essay')."
    )
    parser.add_argument(
        "--films",
        help="Comma-separated list of target films (e.g., 'Avatar (2009), Avatar: The Way of Water (2022)')."
    )
    parser.add_argument(
        "-f", "--force",
        action="store_true",
        help="Force initialization even if target directory is not empty."
    )
    return parser.parse_args()

def main():
    args = parse_args()
    
    # Paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source_dir = os.path.dirname(script_dir)
    target_dir = os.path.abspath(args.target_dir)

    print("====================================================")
    print("🎬 Movie Analysis Project Initializer")
    print("====================================================")
    print(f"Source Boilerplate: {source_dir}")
    print(f"Target Directory:   {target_dir}\n")

    # Validate target directory
    if os.path.exists(target_dir):
        if os.listdir(target_dir) and not args.force:
            print(f"❌ Error: Target directory is not empty. Use -f/--force to overwrite or merge.")
            sys.exit(1)
    else:
        print(f"📁 Creating target directory: {target_dir}")
        os.makedirs(target_dir, exist_ok=True)

    # 1. Directories to copy
    dirs_to_copy = ["prompts", "resources"]
    for d in dirs_to_copy:
        src_path = os.path.join(source_dir, d)
        dst_path = os.path.join(target_dir, d)
        if os.path.exists(src_path):
            print(f"✨ Copying directory: {d} -> {dst_path}")
            if os.path.exists(dst_path):
                shutil.rmtree(dst_path)
            shutil.copytree(src_path, dst_path)
        else:
            print(f"⚠️ Warning: Source directory '{d}' not found in boilerplate.")

    # 2. Files to copy directly
    files_to_copy = ["TEXT_BASED_ANALYSIS_METHODOLOGY.md", "movie_analysis_pipeline_blueprint.md"]
    for f in files_to_copy:
        src_path = os.path.join(source_dir, f)
        dst_path = os.path.join(target_dir, f)
        if os.path.exists(src_path):
            print(f"📄 Copying file: {f} -> {dst_path}")
            shutil.copy2(src_path, dst_path)
        else:
            print(f"⚠️ Warning: Source file '{f}' not found in boilerplate.")

    # 3. Required empty directories to set up
    output_dir = os.path.join(target_dir, "output")
    print(f"📁 Creating required directory structure: output/")
    os.makedirs(output_dir, exist_ok=True)

    # 4. Initialize and customize state.md
    src_state = os.path.join(source_dir, "state.md")
    dst_state = os.path.join(target_dir, "state.md")
    
    if os.path.exists(src_state):
        print(f"📝 Initializing state.md...")
        with open(src_state, "r", encoding="utf-8") as f:
            state_content = f.read()

        # Customizing goal & title
        title = args.title or "[Film/Franchise Title]"
        if args.goal:
            goal = args.goal
        elif args.title:
            goal = f"Analyze the {title} franchise to produce a definitive analysis video essay."
        else:
            goal = '[Define project goal, e.g., "Analyze all 5 films in Franchise X to produce a definitive tier list video essay."]'

        # Process films list
        films_list = []
        if args.films:
            films_list = [f.strip() for f in args.films.split(",") if f.strip()]
        
        num_films = f"{len(films_list)} films" if films_list else "[List number of films]"

        # Replacements
        state_content = state_content.replace(
            '[Define project goal, e.g., "Analyze all 5 films in Franchise X to produce a definitive tier list video essay."]',
            goal
        )
        state_content = state_content.replace(
            '[List number of films]',
            num_films
        )

        # Replace per-film table rows
        if films_list:
            table_header = "| Film | Research | Technical | Narrative | Objective | Stage 4 | Era Score |\n|------|----------|-----------|-----------|-----------|---------|-----------|"
            # Find table rows in original content
            start_table_marker = "| Film | Research |"
            
            # Construct new film rows
            new_rows = []
            for film in films_list:
                new_rows.append(f"| {film} | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |")
            new_table_str = table_header + "\n" + "\n".join(new_rows)
            
            # Find the section to replace
            lines = state_content.splitlines()
            new_lines = []
            skipping = False
            replaced_table = False
            
            for line in lines:
                if line.strip().startswith("| Film | Research |"):
                    skipping = True
                    if not replaced_table:
                        new_lines.append(new_table_str)
                        replaced_table = True
                    continue
                if skipping:
                    if line.strip().startswith("|") or line.strip() == "":
                        continue
                    else:
                        skipping = False
                new_lines.append(line)
            
            state_content = "\n".join(new_lines)

        with open(dst_state, "w", encoding="utf-8") as f:
            f.write(state_content)
        print("✅ state.md customized and initialized.")
    else:
        print("❌ Error: state.md not found in boilerplate. Cannot initialize state file.")

    print("\n🎉 Project initialization complete!")
    print(f"Explore the new analysis pipeline workspace at:\n👉 {target_dir}")
    print("====================================================")

if __name__ == "__main__":
    main()
