with open('/home/rohit/JEV-Based-Router/JEV-Based-Router/frontend/src/app.js', 'r') as f:
    lines = f.readlines()

# Fix line 241 (0-indexed: 240) - replace with a simpler escape function
lines[240] = "    return String(s).replace(/[&<>\\\"/']/g, c => ({'&': '&', '<': '<', '>': '>', '\\\"': '\\\"', \"'\": \"'\"})[c]);\n"

with open('/home/rohit/JEV-Based-Router/JEV-Based-Router/frontend/src/app.js', 'w') as f:
    f.writelines(lines)

print('Fixed escapeHtml function')