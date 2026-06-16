from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

# =====================================================================
# 🧹 SMART NORMALIZER
# =====================================================================
def normalize(text):
    text = text.lower()
    
    # remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    
    # common slang fixes
    text = text.replace("plz", "please")
    text = text.replace("diff", "difference")
    text = text.replace("py", "python")
    text = text.replace("cpp", "c++")
    
    # Urdu roman shortcuts
    text = text.replace("kia", "kya")
    text = text.replace("ha", "hai")
    
    return text

# =====================================================================
# 🔥 SMART INTENT DETECTOR
# =====================================================================
def detect_intent(p):
    code_keywords = ["code", "program", "write", "example", "implement", "banao"]
    explain_keywords = ["explain", "kya hai", "why", "meaning", "samjhao", "farq", "difference"]
    bug_keywords = ["error", "bug", "fix", "issue", "problem", "wrong"]

    if any(w in p for w in bug_keywords):
        return "debug"
    if any(w in p for w in explain_keywords):
        return "explain"
    if any(w in p for w in code_keywords):
        return "generate"
    return "generate"

# =====================================================================
# 🔥 SMART KNOWLEDGE BASE ENGINE (The 1000+ Query Handler)
# =====================================================================
def generate_code(prompt):
    p = normalize(prompt)
    
    intent = detect_intent(p)
    p_safe = p.replace("c++", "cpp")
    
    is_cpp = any(word in p for word in ["c++", "cpp", "cplusplus"])
    is_py = any(word in p for word in ["python", "py"])
    is_diff = "difference" in p_safe or "vs" in p_safe or "farq" in p_safe

    question_words = [
        "what", "why", "how", "explain", "difference",
        "kya", "kyun", "kaise", "farq", "meaning"
    ]
    is_question = any(word in p for word in question_words)

    # 🚨 NEW FIX: CODE PASTE TRAP (Idiot-Proofing the App)
    if "#include" in p_safe or "cout <<" in p_safe or "print(" in p_safe or "int main" in p_safe:
        return "⚠️ Bhai aapne sawal ki jagah direct code paste kar diya hai aur 'Generate' daba diya! 😅\n\n'Generate' button ka kaam aapki English/Urdu parh kar naya code likhna hai.\n👉 Agar is paste kiye hue code ko samajhna hai toh neechay '💡 Explain' dabayein.\n👉 Agar isme se error nikalna hai toh '🐞 Find Bug' dabayein."

    # -----------------------------------------------------------------
    # 📝 SECTION 0: BASIC MATH & CALCULATION (100% Dynamic)
    # -----------------------------------------------------------------
    math_keywords = ["add", "sum", "subtract", "minus", "multiply", "divide", "division", "modulo"]
    if any(word in p_safe for word in math_keywords):
        
        # Determine the correct operator and name based on user prompt
        if "multiply" in p_safe:
            op, name = "*", "Multiplication"
        elif "subtract" in p_safe or "minus" in p_safe:
            op, name = "-", "Subtraction"
        elif "divide" in p_safe or "division" in p_safe:
            op, name = "/", "Division"
        elif "modulo" in p_safe:
            op, name = "%", "Modulo"
        else:
            op, name = "+", "Addition"
            
        if is_cpp: 
            return f"C++ {name} Code:\n\n#include <iostream>\nusing namespace std;\n\nint main() {{\n    int a = 20, b = 10;\n    cout << \"{name} Result: \" << a {op} b << endl;\n    return 0;\n}}"
        return f"Python {name} Code:\n\na = 20\nb = 10\nprint('{name} Result:', a {op} b)"

    # -----------------------------------------------------------------
    # 📦 SECTION 1: VARIABLES, DATA TYPES & CASTING
    # -----------------------------------------------------------------
    if "variable" in p_safe or "data type" in p_safe or "int " in p_safe or "float" in p_safe or "double" in p_safe or "bool" in p_safe:
        if is_diff and ("int" in p_safe and "float" in p_safe): 
            return "💡 Difference: `int` bina point wale numbers (10, -5) ke liye hai. `float` chote decimals (3.14) ke liye, aur `double` (C++ mein) bare decimals ke liye hota hai."
        if is_diff: 
            return "💡 Difference: Python 'Dynamically Typed' hai (type khud pick karta hai). C++ 'Statically Typed' hai (pehle batana parta hai int hai ya float)."
        if "check" in p_safe and "type" in p_safe: 
            return "Python mein Data Type check karna:\n\nx = 10\nprint(type(x))  # Output: <class 'int'>"
        if "constant" in p_safe or "const" in p_safe: 
            return "C++ Constant Variable (Cannot be changed):\n\nconst float PI = 3.14159;\n// PI = 3.0; // Yeh error dega"
        if "cast" in p_safe or "convert" in p_safe: 
            return "Typecasting (Ek type se dusre mein badalna):\nPython: `str_val = str(10)` ya `int_val = int(3.14)`\nC++: `int val = (int)3.14;` ya `static_cast<int>(3.14);`"
        if "f-string" in p_safe or "format" in p_safe: 
            return "Python f-string (Formatted Output):\n\nage = 21\nprint(f'My age is {{age}}')"
        if "swap" in p_safe:
            if "without" in p_safe: return "Python Swap (No 3rd variable):\n\na, b = 10, 20\na, b = b, a"
            return "C++ Swap:\n\nint a = 10, b = 20, temp;\ntemp = a;\na = b;\nb = temp;"
        if "multiple" in p_safe and "line" in p_safe: 
            return "Python Multiple Variables in one line:\n\nx, y, z = 10, 20, 30"
        if "string" in p_safe and "add" in p_safe and "integer" in p_safe:
            return "🛠️ TypeError: Python mein string aur int direct add nahi hote. Pehle int ko string mein convert karein: `print('Age: ' + str(21))`"
        if is_cpp: 
            return "C++ Variables & Data Types:\n\nint age = 20;\nfloat price = 9.99;\ndouble exact_price = 9.99999;\nbool is_true = true;\nstring name = \"Haroon\";"
        return "Python Variables & Data Types:\n\nage = 20\nprice = 9.99\nis_true = True\nname = 'Haroon'"

    # -----------------------------------------------------------------
    # 📥 SECTION 2: INPUT / OUTPUT & BUFFERS
    # -----------------------------------------------------------------
    if "input" in p_safe or "cin" in p_safe or "print" in p_safe:
        if "skip" in p_safe or "buffer" in p_safe: 
            return "🛠️ Fix (C++ Buffer Issue): `cin >>` ke baad enter dabane se `\\n` buffer mein reh jata hai jisse agla `getline` skip ho jata hai. Sahi tareeqa:\n\ncin >> age;\ncin.ignore(); // Clears buffer\ngetline(cin, name);"
        if "sentence" in p_safe or "space" in p_safe: 
            return "C++ string with spaces lene ka tareeqa:\n\nstring fullname;\ngetline(cin, fullname);\ncout << fullname;"
        if "endl" in p_safe: 
            return "💡 `endl` C++ mein line break (Enter) ke liye use hota hai. Yeh buffer ko flush bhi karta hai, bilkul `\\n` ki tarah."
        if "always return a string" in p_safe:
            return "💡 Python ka `input()` function by default text (string) leta hai. Number lene ke liye typecast zaroori hai: `num = int(input())`"
        if "multiple variables" in p_safe and "print" in p_safe:
            return "Python mein ek sath print karna:\n\nprint('Name:', name, '| Age:', age)"
        if "decimal places" in p_safe:
            return "C++ mein exactly 2 decimal places dikhana:\n\n#include <iomanip>\ncout << fixed << setprecision(2) << 3.14159; // Output: 3.14"
        if is_cpp: 
            return "C++ Input/Output:\n\nint num;\ncout << \"Enter a number: \";\ncin >> num;\ncout << \"You entered: \" << num;"
        return "Python Input/Output:\n\nname = input('Enter name: ')\nprint('Hello', name)"

    # -----------------------------------------------------------------
    # ⚙️ SECTION 3: OPERATORS (+, -, %, /, //, ++, --, AND, OR)
    # -----------------------------------------------------------------
    if "operator" in p_safe or "%" in p_safe or "++" in p_safe or "/" in p_safe or "==" in p_safe:
        if is_diff and "=" in p_safe and "==" in p_safe:
            return "💡 Difference: Single `=` value assign (store) karne ke liye hai (`x = 5`). Double `==` check karne ke liye hai ke barabar hai ya nahi (`if x == 5:`)."
        if "modulo" in p_safe or "%" in p_safe: 
            return "💡 Modulo (%) remainder (baqiya) nikalta hai.\nEven/Odd check karna:\n`if (num % 2 == 0) // Even`"
        if is_diff and "/" in p_safe and "//" in p_safe: 
            return "💡 Difference (Python): `/` exact decimal answer deta hai (5/2 = 2.5). `//` point ke baad wali value hata deta hai (Floor division: 5//2 = 2)."
        if "++" in p_safe or "--" in p_safe: 
            return "💡 Increment/Decrement:\nC++ mein `x++` (add 1) aur `x--` (minus 1) hota hai.\nPython mein `++` ya `--` nahi hota, wahan `x += 1` aur `x -= 1` use karte hain."
        if "and" in p_safe or "or" in p_safe or "&&" in p_safe or "logical" in p_safe: 
            return "Logical Operators:\nPython: `and`, `or`, `not` (e.g., `if a > 0 and b > 0:`)\nC++: `&&`, `||`, `!` (e.g., `if (a > 0 && b > 0)`)"

    # -----------------------------------------------------------------
    # 🔀 SECTION 4: IF-ELSE, SWITCH & TERNARY
    # -----------------------------------------------------------------
    if "if" in p_safe or "else" in p_safe or "switch" in p_safe or "ternary" in p_safe:
        if "switch" in p_safe: 
            if is_py: return "💡 Python mein C++ jaisa `switch-case` nahi hota. Iski jagah `if-elif-else` use hota hai."
            return "C++ Switch Case Example:\n\nint day = 1;\nswitch(day) {\n    case 1: \n        cout << \"Monday\"; \n        break;\n    default: \n        cout << \"Invalid\";\n}"
        if "ternary" in p_safe: 
            return "Ternary Operator (One-line If-Else):\nC++: `int max = (a > b) ? a : b;`\nPython: `max = a if a > b else b`"
        if "nested" in p_safe: 
            return "Nested If (Condition ke andar Condition):\n\nif x > 0:\n    if x % 2 == 0:\n        print('Positive and Even')"
        if "always evaluating to true" in p_safe:
            return "🛠️ Fix (C++): Agar aapne `if (x = 5)` likha hai (single =), toh yeh hamesha True hoga. Hamesha double equals `if (x == 5)` use karein comparison ke liye."
        if "indentationerror" in p_safe:
            return "🛠️ IndentationError Fix: Python mein spaces bohot zaroori hain. `if` block ke neechay wali line mein exactly 4 spaces (ya 1 Tab) hone chahiye."
        return "Python If-Elif-Else:\n\nmarks = 85\nif marks >= 90:\n    print('Grade A')\nelif marks >= 80:\n    print('Grade B')\nelse:\n    print('Grade C')"

   # -----------------------------------------------------------------
    # 🔄 SECTION 5: LOOPS (For, While, Infinite, Break/Continue)
    # -----------------------------------------------------------------
    if "loop" in p_safe or "for " in p_safe or "while " in p_safe:  
        if is_diff and ("for " in p_safe and "while " in p_safe): 
            return "💡 Difference: `For` loop tab use karein jab exactly pata ho kitni dafa chalana hai. `While` loop tab use karein jab kisi condition par depend ho."
        if "infinite" in p_safe: 
            return "🛠️ Infinite Loop Fix: Loop is liye nahi ruk raha kyunke condition hamesha True hai. Loop ke andar variable ko update karein (jaise `i++`) ya bahar nikalne ke liye `break;` lagayein."
        if is_diff and "break" in p_safe and "continue" in p_safe: 
            return "💡 Difference: `break` loop ko mukammal tor par rok kar bahar nikal deta hai. `continue` sirf us current round ko skip karta hai aur loop agle round par chala jata hai."
        if "backwards" in p_safe or "reverse" in p_safe: 
            return "Python Reverse Loop (10 to 1):\n\nfor i in range(10, 0, -1):\n    print(i)"
        if "do-while" in p_safe or "do while" in p_safe: 
            if is_py: return "💡 Python mein do-while loop nahi hota. Iska alternate ek infinite while loop bana kar if condition aur break lagana hai."
            return "C++ Do-While (Runs at least once):\n\nint i = 1;\ndo {\n    cout << i << \" \";\n    i++;\n} while(i <= 5);"
        if "range" in p_safe:
            return "💡 Python `range()` Function:\n`range(start, stop, step)`\n`for i in range(1, 10, 2):` -> 1 se 9 tak chalega, 2 ke gap se (1, 3, 5, 7, 9)."
        if "exit" in p_safe:
            return "Python While loop till 'exit':\n\nwhile True:\n    user_input = input('Type exit to stop: ')\n    if user_input == 'exit':\n        break"
        if "nested" in p_safe and ("pattern" in p_safe or "triangle" in p_safe):
            return "Python Nested Loop Pattern:\n\nfor i in range(1, 6):          # Rows\n    for j in range(1, i + 1):  # Columns\n        print('*', end=' ')\n    print()  # New line"
        if is_cpp and "for " in p_safe: 
            return "C++ Standard For Loop:\n\nfor(int i = 1; i <= 5; i++) {\n    cout << \"Iteration: \" << i << endl;\n}"
        if "for " in p_safe:
            return "Python For Loop:\n\nfor i in range(5):\n    print(i)"
        return "Python While Loop:\n\ncount = 0\nwhile count < 5:\n    print(count)\n    count += 1"
    
    # -----------------------------------------------------------------
    # 📚 SECTION 6: 1D ARRAYS & LISTS
    # -----------------------------------------------------------------
    if ("array" in p_safe or "list" in p_safe) and "2d" not in p_safe and "matrix" not in p_safe:
        if is_diff: 
            return "💡 Difference: C++ Array ka size fix hota hai aur sirf same type ka data rakhti hai. Python List automatically bari/choti ho sakti hai aur mixed data (int, string, bool) ek sath rakh sakti hai."
        if "out of bounds" in p_safe or "indexerror" in p_safe: 
            return "🛠️ Index Error Fix: Array/List ki counting 0 se shuru hoti hai. Agar size 5 hai, toh elements 0 se 4 tak honge. Aap size se bahar ka number (index) access karne ki koshish kar rahe hain."
        if "append" in p_safe or "add" in p_safe: 
            return "Python Add Element:\n\nmy_list = [10, 20]\nmy_list.append(30)  # List ke aakhir mein 30 add ho jayega"
        if "length" in p_safe or "size" in p_safe: 
            return "Find Array Length/Size:\nPython: `length = len(my_list)`\nC++: `int size = sizeof(arr) / sizeof(arr[0]);`"
        if "reverse" in p_safe: 
            return "Reverse Array/List:\nPython Shortcut: `my_list[::-1]`\nC++: Loop lagayein ulta `for(int i = size-1; i >= 0; i--)`"
        if "sort" in p_safe: 
            return "Sort Array (Ascending):\nPython: `my_list.sort()`\nC++: `#include <algorithm>` use karein phir `sort(arr, arr + size);`"
        if "max" in p_safe or "min" in p_safe:
            return "Python List Max/Min:\n\nmy_list = [10, 50, 20, 5]\nprint('Max:', max(my_list))\nprint('Min:', min(my_list))"
        if "remove" in p_safe:
            return "Python Remove Element:\n\nmy_list.remove(50) # Removes the value 50\n# OR\nmy_list.pop(2) # Removes element at index 2"
        if "pass" in p_safe and "function" in p_safe:
            return "C++ Passing 1D Array to Function:\n\nvoid printArray(int arr[], int size) {\n    for(int i=0; i<size; i++) cout << arr[i];\n}"
        if "0 instead of 1" in p_safe:
            return "💡 Array counting starts at 0 because the index represents the 'offset' (distance) from the starting memory address of the array."
        if is_cpp: 
            return "C++ 1D Array Declare & Loop:\n\nint arr[5] = {10, 20, 30, 40, 50};\nfor(int i=0; i<5; i++) {\n    cout << arr[i] << \" \";\n}"
        return "Python 1D Array (List):\n\narr = [10, 20, 30]\nfor item in arr:\n    print(item)"

    # -----------------------------------------------------------------
    # 🧩 SECTION 7: 2D ARRAYS (MATRICES) & NESTED LISTS
    # -----------------------------------------------------------------
    if "2d" in p_safe or "matrix" in p_safe or "nested list" in p_safe:
        if "[[0]*" in p_safe or "modify all rows" in p_safe or "referencing" in p_safe: 
            return "🛠️ Python Reference Issue Fix: `[[0]*3]*3` use karne se saari rows memory mein ek dusre se link ho jati hain (ek update karoge toh sab hongi). \nSahi tareeqa List Comprehension hai:\n`matrix = [[0 for _ in range(3)] for _ in range(3)]`."
        if "row" in p_safe and "sum" in p_safe: 
            return "Python Sum of Specific Row in 2D Array:\n\nmatrix = [[1, 2, 3], [4, 5, 6]]\nrow_index = 0\nprint('Row Sum:', sum(matrix[row_index])) # Output: 6"
        if "diagonal" in p_safe: 
            return "Python Sum of Main Diagonal:\n\nmatrix = [[1,2], [3,4]]\ndiag_sum = sum(matrix[i][i] for i in range(len(matrix)))\nprint(diag_sum) # 1 + 4 = 5"
        if "transpose" in p_safe: 
            return "Python Matrix Transpose (Rows to Columns):\n\nmatrix = [[1, 2], [3, 4]]\ntranspose = [[matrix[j][i] for j in range(len(matrix))] for i in range(len(matrix[0]))]"
        if "flatten" in p_safe: 
            return "Python Flatten 2D to 1D List:\n\nmatrix = [[1, 2], [3, 4]]\nflat_list = [item for row in matrix for item in row]\nprint(flat_list) # [1, 2, 3, 4]"
        if "access" in p_safe or "2nd row" in p_safe:
            return "💡 2D Array Accessing Element:\nRow 2 aur Col 3 ka element access karna:\nPython: `matrix[1][2]` (Kyunke index 0 se shuru hota hai)\nC++: `arr[1][2];`"
        if "user input" in p_safe and is_cpp:
            return "C++ 2D Array Input from User:\n\nint arr[2][2];\nfor(int i=0; i<2; i++) {\n    for(int j=0; j<2; j++) {\n        cin >> arr[i][j];\n    }\n}"
        if "pass" in p_safe and "function" in p_safe:
            return "C++ Passing 2D Array to Function:\n\nvoid printMatrix(int arr[][3], int rows) {\n    // C++ mein column ka size [3] batana lazmi hai\n}"
        if "jagged" in p_safe:
            return "💡 Jagged Arrays (Rows with different lengths):\nPython easily supports this: `jagged = [[1], [2, 3], [4, 5, 6]]`\nC++ mein array of pointers ya `vector<vector<int>>` use karna parta hai."
        if is_cpp: 
            return "C++ 2D Array (3x3 Matrix):\n\nint arr[3][3] = {\n    {1, 2, 3},\n    {4, 5, 6},\n    {7, 8, 9}\n};\ncout << arr[1][2]; // Prints 6"
        return "Python 2D List Print as Grid:\n\nmatrix = [[1, 2, 3], [4, 5, 6]]\nfor row in matrix:\n    for item in row:\n        print(item, end=' ')\n    print() # Next line for next row"

    # -----------------------------------------------------------------
    # 🚀 SECTION 8: FUNCTIONS
    # -----------------------------------------------------------------
    if "function" in p_safe:
        if is_diff: 
            return "💡 Difference: C++ mein function ka return type (int, void) pehle batana lazmi hai. Python mein `def` use hota hai aur wo koi bhi data type return kar sakta hai."
        if "return" in p_safe:
            if is_cpp: return "C++ Function returning a value:\n\nint add(int a, int b) {\n    return a + b;\n}\nint main() {\n    int result = add(5, 10);\n}"
            return "Python Function returning a value:\n\ndef add(a, b):\n    return a + b\n\nresult = add(5, 10)"

    # Fallback Catch-all
    return f"""🤖 I couldn't fully map your request.

👉 Try:
- "python loop example"
- "c++ array program"
- "difference between for and while"

📌 Your input: {prompt}
"""

# =====================================================================
# 🛠️ ERROR CHECKER (Intelligent Traps & Parsers)
# =====================================================================
def check_error(code):
    code = code.strip()
    
    # 🚨 REVERSE TRAP: Check if it's an English Question instead of Code
    code_indicators = ["=", "(", "{", ";", ":", "#", "[", ")", "}"]
    if len(code) < 5 or not any(c in code for c in code_indicators):
        return "⚠️ Yeh code nahi lag raha. Lagta hai aap question paste kar rahe ho. 'Generate' ya 'Explain' use karein."

    # C++ Strict Traps
    cpp_keywords = ["#include", "cout", "cin", "int main", "std::", "using namespace"]
    if any(k in code for k in cpp_keywords):
        if ";" not in code: return "❌ C++ Syntax Error: Aap lagta hai line ke aakhir mein semicolon (;) lagana bhool gaye hain."
        if "{" in code and "}" not in code: return "❌ C++ Syntax Error: Aapne bracket '{' open kiya hai par close '}' nahi kiya."
        return "⚠️ Yeh C++ ka code lag raha hai. Python ka yeh offline engine isay run nahi kar sakta, C++ ka proper compiler use karein."
    
    # Python Compiler Check
    try:
        compile(code, "<string>", "exec")
        return "✅ Syntax Status: Perfect! Aapke Python code mein koi syntax error nahi hai."
    except SyntaxError as e:
        return f"""❌ Syntax Error at line {e.lineno}
Issue: {e.msg}

💡 Fix Tips:
- Check brackets () {{}} []
- Check indentation (spaces)
- Missing colon ':' after if/for/def
"""
    except Exception as e:
        return f"❌ Logic Error: {str(e)}\n🔧 Apne code ki memory/variables review karein."

# =====================================================================
# 💡 EXPLAIN CODE (Dual Language: English & Roman Urdu)
# =====================================================================
def explain_code(code):
    if len(code) > 1500:
        return "⚠️ Code too large. Please paste a smaller part (function by function)."

    code = code.strip()

    # 🚨 REVERSE TRAP: Check if it's an English Question instead of Code
    if not any(char in code for char in ["=", "(", "{", ";", ":", "#", "["]):
        return "⚠️ Bhai yeh code nahi lag raha, sawal lag raha hai! Code ko explain karwane ke liye proper code paste karein. Sawal puchne ke liye '⚙️ Generate / Ask' dabayein."

    p_lower = code.lower()
    # 🔍 Check User's Language Intent
    use_urdu = "roman urdu" in p_lower or "simple" in p_lower or "urdu" in p_lower or "asaan" in p_lower

    if use_urdu:
        exp = "💡 Logic Overview (Asaan Zabaan Mein):\n\n"
        if "#include" in code: exp += "👉 Yeh C++ ka program hai jisme libraries load ki gayi hain.\n"
        if "=" in code: exp += "👉 Variables banaye gaye hain taakay data (numbers/text) store kiya ja sake.\n"
        if "int " in code or "float " in code or "string " in code: exp += "👉 Data types define kiye gaye hain taakay system ko pata chale kaisa data aayega.\n"
        if "+" in code or "-" in code or "*" in code or "/" in code or "%" in code: exp += "👉 Arithmetic Operators (+, -, etc.) use ho rahe hain hisaab kitab (calculations) ke liye.\n"
        if "if " in code or "elif " in code or "else" in code: exp += "👉 If-Else Condition chal rahi hai. Matlab program koi decision le raha hai.\n"
        if "for " in code or "while " in code: exp += "👉 Loop lagaya gaya hai taakay ek hi kaam baar baar automatically ho sake.\n"
        if "[" in code and "]" in code: exp += "👉 Array/List banayi gayi hai taakay bohot saara data ek sath rakha ja sake.\n"
        if "def " in code or "void " in code or ("(" in code and "{" in code): exp += "👉 Function banaya gaya hai taakay code clean rahay aur baar baar use ho sake.\n"
        if "cin" in code or "input(" in code: exp += "👉 Program user se execution ke waqt input maang raha hai.\n"
        
        return exp if exp != "💡 Logic Overview (Asaan Zabaan Mein):\n\n" else "Yeh ek basic syntax code hai."
    else:
        exp = "💡 Step-by-step Explanation:\n\n"
        exp += "1️⃣ Purpose:\n"
        exp += "2️⃣ Variables:\n"
        exp += "3️⃣ Logic Flow:\n"
        exp += "4️⃣ Output Behavior:\n\n"

        if "#include" in code: exp += "👉 This is a C++ program with preprocessor directives included.\n"
        if "=" in code: exp += "👉 Variables are declared and initialized to store data in memory.\n"
        if "int " in code or "float " in code or "string " in code: exp += "👉 Data types are explicitly defined to allocate specific memory formats.\n"
        if "+" in code or "-" in code or "*" in code or "/" in code or "%" in code: exp += "👉 Arithmetic operators are being used to perform mathematical calculations.\n"
        if "if " in code or "elif " in code or "else" in code: exp += "👉 If-Else conditional statements are implemented for decision-making logic.\n"
        if "for " in code or "while " in code: exp += "👉 A loop is implemented to iterate and execute the code block multiple times.\n"
        if "[" in code and "]" in code: exp += "👉 An Array/List data structure is utilized to store a collection of elements.\n"
        if "def " in code or "void " in code or ("(" in code and "{" in code): exp += "👉 A Function/Method is defined to encapsulate and reuse logic.\n"
        if "cin" in code or "input(" in code: exp += "👉 The program is pausing to take standard input from the user.\n"
        
        return exp if exp != "💡 Step-by-step Explanation:\n\n1️⃣ Purpose:\n2️⃣ Variables:\n3️⃣ Logic Flow:\n4️⃣ Output Behavior:\n\n" else "This is a basic syntax snippet."

# =====================================================================
# 🌐 ROUTES (Flask API)
# =====================================================================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    return jsonify({"code": generate_code(request.json.get("prompt", ""))})

@app.route("/error", methods=["POST"])
def error():
    return jsonify({"result": check_error(request.json.get("code", ""))})

@app.route("/explain", methods=["POST"])
def explain():
    return jsonify({"result": explain_code(request.json.get("code", ""))})

if __name__ == "__main__":
    app.run(debug=True)