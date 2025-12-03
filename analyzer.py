import ast

class ToxicReviewer(ast.NodeVisitor):
    def __init__(self):
        self.complaints = [] # Danh sách các lời chê bai

    # 1. Soi tên biến (Variable Naming)
    def visit_Assign(self, node):
        for target in node.targets:
            if isinstance(target, ast.Name):
                var_name = target.id
                
                # Luật: Cấm đặt tên 1 ký tự (a, b, x...)
                if len(var_name) == 1:
                    self.complaints.append(f"Biến '{var_name}'? Tiếc tiền mua bàn phím hay sao mà đặt tên ngắn thế?")
                
                # Luật: Cấm đặt tên 'temp', 'tmp'
                if var_name in ['temp', 'tmp', 'dummy']:
                    self.complaints.append(f"'{var_name}' là cái gì? Đặt tên cho có tâm chút đi!")

        self.generic_visit(node)

    # 2. Soi tên hàm (Function Naming)
    def visit_FunctionDef(self, node):
        func_name = node.name
        
        # Luật: Tên hàm phải viết thường (snake_case)
        # Nếu có chữ Viết Hoa -> Chửi
        if any(x.isupper() for x in func_name):
            self.complaints.append(f"Hàm '{func_name}' sao lại viết hoa? Python dùng snake_case (ví_dụ_thế_này) cơ mà!")
            
        # Luật: Hàm quá dài (> 10 dòng)
        func_length = node.end_lineno - node.lineno
        if func_length > 15:
             self.complaints.append(f"Hàm '{func_name}' dài {func_length} dòng. Chia nhỏ ra! Code hay sớ Táo Quân thế?")
        
        self.generic_visit(node)

def scan_code(file_path):
    """Hàm này sẽ được main.py gọi để lấy danh sách lỗi"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()
        
        tree = ast.parse(code)
        reviewer = ToxicReviewer()
        reviewer.visit(tree)
        
        return reviewer.complaints # Trả về list các câu chửi
    except Exception as e:
        # Nếu code lỗi cú pháp không chạy được
        return [f"Code lỗi cú pháp (Syntax Error) rồi: {str(e)}"]