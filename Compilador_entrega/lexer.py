"""Analizador lexico en Python puro. Reconoce tokens y continua tras errores."""
import re
import ast as py_ast
import json
from typing import List, Tuple, NamedTuple

class Token(NamedTuple):
    type: str
    value: str
    line: int
    column: int

class LexicalError(NamedTuple):
    message: str
    char: str
    line: int
    column: int

class Lexer:
    KEYWORD_MAP = {
        'int':'PR_INT', 'float':'PR_FLOAT', 'string':'PR_STRING', 'void':'PR_VOID',
        'if':'PR_IF', 'else':'PR_ELSE', 'while':'PR_WHILE', 'for':'PR_FOR',
        'return':'PR_RETURN', 'break':'PR_BREAK', 'continue':'PR_CONTINUE'
    }
    TOKEN_SPECIFICATION = [
        ('NEWLINE', r'\n'), ('SKIP', r'[ \t\r]+'),
        ('COMMENT_SINGLE', r'//[^\n]*'), ('COMMENT_MULTI', r'/\*[\s\S]*?\*/'),
        ('UNTERMINATED_COMMENT', r'/\*[\s\S]*\Z'),
        ('FLOAT_LITERAL', r'(?:\d+\.\d*|\.\d+)(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+'),
        ('INT_LITERAL', r'\d+'),
        ('STRING_LITERAL', r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\''),
        ('UNTERMINATED_STRING', r'"(?:\\.|[^"\\\n])*(?=\n|\Z)|\'(?:\\.|[^\'\\\n])*(?=\n|\Z)'),
        ('ID', r'[A-Za-z_][A-Za-z0-9_]*'),
        ('OP_REL', r'==|!=|<=|>='), ('OP_ASSIGN', r'='),
        ('OP_ARITH', r'[+*/-]'), ('OP_REL_SIMPLE', r'[<>]'), ('OP_LOGIC', r'!'),
        ('DELIMITER', r'[(){};,]'), ('MISMATCH', r'.')
    ]
    def __init__(self, code: str):
        self.code = code
        parts = [f'(?P<{n}>{p})' for n,p in self.TOKEN_SPECIFICATION]
        self.regex = re.compile('|'.join(parts))
    def tokenize(self) -> Tuple[List[Token], List[LexicalError]]:
        tokens, errors = [], []
        line, line_start = 1, 0
        for mo in self.regex.finditer(self.code):
            kind, value, pos = mo.lastgroup, mo.group(), mo.start()
            col = pos - line_start + 1
            if kind == 'NEWLINE':
                line += 1; line_start = mo.end(); continue
            if kind in ('SKIP','COMMENT_SINGLE'):
                continue
            if kind == 'COMMENT_MULTI':
                n = value.count('\n')
                if n: line += n; line_start = pos + value.rfind('\n') + 1
                continue
            if kind == 'UNTERMINATED_COMMENT':
                errors.append(LexicalError('Comentario multilínea sin cerrar', value[:2], line, col)); break
            if kind == 'UNTERMINATED_STRING':
                errors.append(LexicalError('Cadena sin cerrar', value[:1], line, col)); continue
            if kind == 'MISMATCH':
                errors.append(LexicalError('Carácter no reconocido', value, line, col)); continue
            if kind == 'ID' and value in self.KEYWORD_MAP:
                kind = self.KEYWORD_MAP[value]
            if kind == 'STRING_LITERAL':
                try: value = json.dumps(py_ast.literal_eval(value), ensure_ascii=False)
                except (ValueError, SyntaxError): pass
            tokens.append(Token(kind, value, line, col))
        tokens.append(Token('EOF','',line, max(1,len(self.code.rsplit('\n',1)[-1])+1)))
        return tokens, errors
