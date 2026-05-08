with open("test_results.txt", "rb") as f:
    content = f.read().decode("utf-16", errors="ignore")
    lines = content.splitlines()
    printing = False
    for line in lines:
        if "test_07_signup_success" in line:
            printing = True
        if printing:
            print(line)
            if "----------------------------------------------------------------------" in line and not line.startswith("---"):
                 # But wait, there are two separators. One before and one after.
                 pass
        if line.startswith("ERROR:") and printing and "test_07" not in line:
            printing = False
