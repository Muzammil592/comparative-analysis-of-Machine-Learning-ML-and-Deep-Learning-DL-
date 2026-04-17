from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE


REPORT_TEXT = """Mini-Compiler for a C-like Language  Project Report

1. Introduction

This project implements a small compiler front-end for a restricted, C-like language. The main goal is to walk through the classical compilation phases on a manageable subset of the language, while still supporting realistic constructs such as variables, arithmetic, and basic control flow.

The compiler currently performs:

- Lexical analysis
- Syntax analysis
- Semantic analysis (with a symbol table)
- Intermediate code generation (Three-Address Code, TAC)

The supported language features include:

- Basic data types: int, float
- Control structures: ifelse, while, and for
- Statements: variable declaration, assignment, and simple input/output
- Arithmetic and relational expressions

The implementation is in Python using PLY (Python LexYacc), which provides a lexer and an LALR(1) parser framework similar in spirit to traditional Lex/Yacc.

2. Language Subset and Design Goals

The language subset is intentionally small but practical. The main goals were:

- Focus on the structure of a compiler rather than full C complexity.
- Keep syntax close enough to C that examples look familiar.
- Make semantic rules simple to manage.

To achieve this, the design makes a few simplifications:

- Only basic scalar types (int, float) are supported.
- No structs, pointers, arrays, or functions.
- Control-flow blocks (if, while, for) contain a simple sequence of statements without nested scopes.
- The implementation currently assumes a single, global scope.

This strikes a balance between realism and clarity: the core ideas of parsing, type checking, symbol tables, and code generation are all present, but without being buried under too many edge cases.

3. Overall Architecture and Workflow

The compiler is organized into several logical modules:

- Lexer module: defines tokens and regular expressions to turn source text into a stream of tokens.
- Parser module: contains the grammar rules for the language and the associated semantic actions, including calls into the symbol table and code generator.
- Symbol table module: manages declared identifiers, their types, and basic semantic checks.
- Intermediate code (ICG) module: stores Three-Address Code instructions and provides helper functions for labels, temporaries, and code reordering.
- Driver module: reads the input file, invokes the parser, and then prints the symbol table and final TAC.

The high-level workflow is:

- Read the source program from a file.
- Run the lexer and parser (PLY handles tokenization under the hood as parsing proceeds).
- During parsing, semantic checks run and TAC is emitted incrementally.
- After parsing, the symbol table is displayed.
- The final TAC list is printed in execution order.

4. Lexer Design

The lexer is built on PLYs Lex component. Its job is to convert raw source text into tokens that the parser can work with.

Key aspects:

- Token types: identifiers, numbers (integers and floats), arithmetic operators (+, -, *, /), relational operators (<, >, <=, >=, ==, !=), assignment operator =, punctuation (;, ,, (, ), {, }), and keywords.
- Keywords: reserved words such as int, float, if, else, while, for are recognized separately from generic identifiers.
- Regular expressions: PLY uses regex rules to match identifiers, numbers, and operators.
- Error handling: illegal characters are reported by a dedicated error rule in the lexer.

The result is a token stream that provides the parser with all the information it needs to build higher-level constructs.

5. Parser, Grammar, and Operator Precedence

The parser uses PLYs Yacc component and implements an LALR(1) grammar for the language. The grammar is specified in Python functions whose docstrings define the productions.

At the top level, the structure is:

- program : statements
- statements : statements statement | statement

Each statement can be one of:

- Declarations (for example, int x; or float y;)
- Assignments (for example, x = 5; or y = x + 1;)
- If or ifelse statements
- While loops
- For loops

Expressions are defined to support nested arithmetic and grouping:

- Binary arithmetic:
  - expression : expression PLUS expression
  - expression : expression MINUS expression
  - expression : expression TIMES expression
  - expression : expression DIVIDE expression
- Grouping:
  - expression : LPAREN expression RPAREN
- Terminals:
  - expression : NUMBER
  - expression : ID

Relational conditions are expressed as:

- condition : expression LT expression
- condition : expression GT expression
- condition : expression LE expression
- condition : expression GE expression
- condition : expression EQ expression
- condition : expression NE expression

Operator precedence is explicitly defined in the parser so that expressions like a + b * c are parsed correctly without excessive parentheses.

Empty (epsilon) productions are used where needed, especially for parts of a for loop that are optional (such as initialization or update).

6. Symbol Table and Semantic Analysis

Semantic analysis ensures that the parsed program makes sense beyond just being syntactically valid.

The symbol table is implemented as a Python dictionary-like structure that maps each variable name to its attributes, such as type. In this project:

- Scope: a single global scope is supported for simplicity.
- Insertion: when encountering a declaration, the symbol table inserts the variable name and its type. Redeclaration typically triggers an error.
- Lookup: on variable use (for example, in expressions or assignments), the symbol table is queried to ensure the variable was declared. Use-before-declaration raises a semantic error.
- Type checking:
  - Arithmetic expressions are checked for type compatibility (for example, mixing int and float is handled in a controlled way).
  - Assignments verify that the right-hand side expression is type-compatible with the left-hand side variable.

Typical error messages include:

- Syntax Error at 'x'
- Semantic Error: Undeclared variable 'x'

This layer guarantees that only semantically meaningful programs move on to code generation.

7. Intermediate Code Generation (Three-Address Code)

The compiler generates intermediate code in the form of Three-Address Code (TAC). Each instruction is a simple operation with at most three operands, which is convenient for later optimization or translation to machine code.

The ICG module maintains:

- A list that stores TAC lines as strings.
- An emit function that appends a new TAC instruction.
- Helpers:
  - new_temp: creates fresh temporaries like t1, t2, and so on.
  - new_label: creates labels like L1, L2, and so on.
  - get_position: returns the current index in the TAC list, used to remember where to insert jumps or labels later.
  - Additional helpers such as insert_at and move_block are used to fix ordering issues caused by bottom-up parsing.

For expressions, the pattern is straightforward:

- When the parser reduces a binary expression like a + b, it:
  - Allocates a new temporary, say t1.
  - Emits the instruction t1 = a + b.
  - Returns t1 as the value of the expression node.

This same pattern applies to all arithmetic and relational operators.

8. Control Flow: If, While, and For

Control-flow constructs require more careful handling, because PLYs bottom-up parsing means that child components may emit code before the parent rule has a chance to insert jumps and labels.

Conditions such as x < y generate their own TAC. In addition to returning the temporary holding the result, the condition rule can record the TAC position right after this line, so that the parent if statement or loop knows where to insert an ifFalse jump.

For if or ifelse statements, the parser typically:

- Parses and emits the condition code.
- Parses and emits the then statements.
- Optionally parses and emits the else statements.
- Uses helper functions to insert:
  - An ifFalse jump at the condition position.
  - A jump to skip the else block.
  - Labels for the start of the else block and the end of the whole if.

While loops conceptually generate:

Lstart:
    t1 = condition
    ifFalse t1 goto Lend
    body
    goto Lstart
Lend:

The current implementation sketches this structure and can be further refined to use the same position-based strategy as if and for.

For loops are broken down into initialization, condition, update, and body, and the code is reordered (using recorded positions and move_block) so that the final TAC follows the standard loop structure:

init
Lstart:
    cond_eval
    ifFalse cond_temp goto Lend
    body
    update
    goto Lstart
Lend:

This approach produces clean, readable intermediate code for loops despite the constraints of bottom-up parsing.

9. Error Handling

Error handling happens at three levels:

- Lexical errors: illegal characters are reported when the lexer cannot match them to any token.
- Syntax errors: a parser error function reports unexpected tokens or unexpected end-of-file.
- Semantic errors: the symbol table reports undeclared variables, redeclarations, and type mismatches.

Some empty productions are used to recover from minor syntax errors so that the parser can continue and report multiple issues in one pass.

10. Testing and Example Programs

The compiler has been tested with small programs that include both straight-line code and control flow.

An ifelse example:

int x; int y;
x = 5; y = 10;
if (x < y) { x = x + 1; } else { y = y + 1; }

produces TAC that evaluates the condition, branches correctly between the then and else parts, and continues at a common end label.

A while example:

int i; int sum;
i = 0; sum = 0;
while (i < 5) { sum = sum + i; i = i + 1; }

generates labels for loop start and end, temporaries for the condition and arithmetic, and a back-edge that repeats until the condition fails.

These examples confirm that declarations populate the symbol table correctly, expressions allocate temporaries and propagate their names through the grammar, and conditionals and loops generate meaningful control-flow structures in TAC.

11. Conclusion and Future Work

This mini-compiler demonstrates the full front-end for a small C-like language, including lexical analysis, parsing, semantic checks with a symbol table, and intermediate code generation using Three-Address Code.

The implementation favors clarity and modularity, making it a good base for experimentation. Natural extensions include richer types, multiple scopes, functions, more precise loop handling, and eventually a back-end that translates TAC to assembly or a virtual machine language.
"""


def configure_styles(document: Document) -> None:
    styles = document.styles

    # Normal body text (Cambria 12pt)
    normal = styles["Normal"]
    normal.font.name = "Cambria"
    normal.font.size = Pt(12)
    if normal.element.rPr is not None:
      normal.element.rPr.rFonts.set(qn("w:ascii"), "Cambria")
      normal.element.rPr.rFonts.set(qn("w:hAnsi"), "Cambria")

    # Reduce extra vertical spacing for normal paragraphs
    n_pf = normal.paragraph_format
    n_pf.space_before = Pt(0)
    n_pf.space_after = Pt(4)
    n_pf.left_indent = Pt(0)
    n_pf.first_line_indent = Pt(0)

    # Heading 1: main title
    h1 = styles["Heading 1"]
    h1.font.name = "Cambria"
    h1.font.size = Pt(18)
    h1.font.bold = True
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(6)

    # Heading 2: section titles (1., 2., ...)
    h2 = styles["Heading 2"]
    h2.font.name = "Cambria"
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(4)

    # Heading 3 (if ever needed)
    h3 = styles["Heading 3"]
    h3.font.name = "Cambria"
    h3.font.size = Pt(13)
    h3.font.bold = True
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(2)

    # Bullet list style (Cambria 12pt, indented more than normal text)
    try:
        bullet = styles["List Bullet"]
    except KeyError:
        bullet = styles.add_style("List Bullet", WD_STYLE_TYPE.PARAGRAPH)

    bullet.font.name = "Cambria"
    bullet.font.size = Pt(12)
    pf = bullet.paragraph_format
    pf.left_indent = Pt(24)          # indent bullet list more than body text
    pf.first_line_indent = Pt(-12)   # hanging indent so bullet sticks out
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)


def add_report_content(document: Document, text: str) -> None:
    # Remove control characters that are not XML-compatible (except newlines)
    cleaned_text = "".join(ch for ch in text if ch == "\n" or ord(ch) >= 32)
    lines = cleaned_text.splitlines()
    first_heading_done = False

    for raw_line in lines:
        line = raw_line.rstrip("\n")

        # Blank line: skip explicit empty paragraphs and rely on style spacing
        if not line.strip():
            continue

        stripped = line.lstrip()

        # First non-empty line is the main document heading
        if not first_heading_done:
            document.add_heading(stripped, level=1)
            first_heading_done = True
            continue

        # Section headings like "1. Introduction"
        if stripped[0].isdigit() and stripped[1:3] == ". ":
            document.add_heading(stripped, level=2)
            continue

        # Bullet points starting with "- "
        if stripped.startswith("- "):
            bullet_text = stripped[2:].strip()
            para = document.add_paragraph(style="List Bullet")
            run = para.add_run(bullet_text)
            run.font.name = "Cambria"
            run.font.size = Pt(12)
            continue

        # Normal paragraph
        para = document.add_paragraph()
        run = para.add_run(stripped)
        run.font.name = "Cambria"
        run.font.size = Pt(12)


def create_report_docx(filename: str = "mini_compiler_report_formatted.docx") -> None:
    doc = Document()
    configure_styles(doc)
    add_report_content(doc, REPORT_TEXT)
    doc.save(filename)


if __name__ == "__main__":
    create_report_docx()
