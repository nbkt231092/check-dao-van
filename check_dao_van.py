import os
import tkinter as tk
from tkinter import filedialog, messagebox
import docx
from difflib import SequenceMatcher
import threading

def read_docx(file_path):
    """Đọc nội dung text từ file docx"""
    try:
        doc = docx.Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        return '\n'.join(full_text)
    except Exception as e:
        return None

def similar(a, b):
    """Tính toán tỷ lệ giống nhau giữa 2 đoạn text"""
    return SequenceMatcher(None, a, b).ratio()

class PlagiarismCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Kiểm Tra Đạo Văn (Docx)")
        self.root.geometry("800x600")
        
        self.target_file = ""
        self.source_dir = ""
        
        self.create_widgets()
        
    def create_widgets(self):
        frame_top = tk.Frame(self.root, padx=10, pady=10)
        frame_top.pack(fill=tk.X)
        
        tk.Label(frame_top, text="File cần kiểm tra (.docx):", width=25, anchor='e').grid(row=0, column=0, padx=5, pady=5)
        self.lbl_target = tk.Label(frame_top, text="Chưa chọn file", width=50, anchor='w', bg="white", relief="sunken")
        self.lbl_target.grid(row=0, column=1, padx=5, pady=5)
        tk.Button(frame_top, text="Chọn File", command=self.browse_target_file, width=15).grid(row=0, column=2, padx=5, pady=5)
        
        tk.Label(frame_top, text="Thư mục bài đã đăng (.docx):", width=25, anchor='e').grid(row=1, column=0, padx=5, pady=5)
        self.lbl_source = tk.Label(frame_top, text="Chưa chọn thư mục", width=50, anchor='w', bg="white", relief="sunken")
        self.lbl_source.grid(row=1, column=1, padx=5, pady=5)
        tk.Button(frame_top, text="Chọn Thư Mục", command=self.browse_source_dir, width=15).grid(row=1, column=2, padx=5, pady=5)
        
        self.btn_check = tk.Button(self.root, text="Bắt đầu kiểm tra", command=self.start_checking, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
        self.btn_check.pack(pady=10)
        
        frame_result = tk.LabelFrame(self.root, text="Kết quả kiểm tra", padx=10, pady=10)
        frame_result.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(frame_result)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.txt_result = tk.Text(frame_result, height=20, yscrollcommand=scrollbar.set, font=("Consolas", 10))
        self.txt_result.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.txt_result.yview)
        
    def browse_target_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Word Documents", "*.docx")])
        if file_path:
            self.target_file = file_path
            self.lbl_target.config(text=file_path)
            
    def browse_source_dir(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.source_dir = dir_path
            self.lbl_source.config(text=dir_path)
            
    def start_checking(self):
        if not self.target_file:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn file cần kiểm tra.")
            return
        if not self.source_dir:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn thư mục chứa các bài đã đăng.")
            return
            
        self.btn_check.config(state=tk.DISABLED, text="Đang kiểm tra...")
        self.txt_result.delete(1.0, tk.END)
        self.txt_result.insert(tk.END, f"Đang đọc file: {os.path.basename(self.target_file)}...\n")
        
        threading.Thread(target=self.check_plagiarism, daemon=True).start()
        
    def check_plagiarism(self):
        target_text = read_docx(self.target_file)
        if target_text is None:
            self.root.after(0, self.show_error, "Lỗi khi đọc file cần kiểm tra. Đảm bảo file không bị hỏng và đúng định dạng .docx.")
            return
            
        max_similarity = 0.0
        most_similar_file = ""
        results = []
        
        files_to_check = [f for f in os.listdir(self.source_dir) if f.lower().endswith('.docx')]
        
        if not files_to_check:
            self.root.after(0, self.update_result, "Không tìm thấy file .docx nào trong thư mục nguồn.\n")
            self.root.after(0, self.reset_button)
            return
            
        self.root.after(0, self.update_result, f"Tìm thấy {len(files_to_check)} file trong thư mục nguồn. Bắt đầu so sánh...\n\n")
            
        for filename in files_to_check:
            file_path = os.path.join(self.source_dir, filename)
            source_text = read_docx(file_path)
            
            if source_text is not None:
                similarity = similar(target_text, source_text) * 100
                results.append((filename, similarity))
                
                if similarity > max_similarity:
                    max_similarity = similarity
                    most_similar_file = filename
                    
                self.root.after(0, self.update_result, f"[+] So sánh với '{filename}': {similarity:.2f}%\n")
            else:
                self.root.after(0, self.update_result, f"[-] Lỗi đọc file: '{filename}' (Bỏ qua)\n")
                
        results.sort(key=lambda x: x[1], reverse=True)
        
        summary = "\n" + "="*60 + "\n"
        summary += "KẾT QUẢ TỔNG QUAN:\n"
        if most_similar_file:
            summary += f">> Bài giống nhất: {most_similar_file}\n"
            summary += f">> Độ giống nhau lớn nhất: {max_similarity:.2f}%\n"
        else:
            summary += "Không có dữ liệu so sánh hợp lệ.\n"
            
        summary += "\nCHI TIẾT XẾP HẠNG:\n"
        for i, (fname, sim) in enumerate(results, 1):
            summary += f"  {i}. {fname}: {sim:.2f}%\n"
            
        self.root.after(0, self.update_result, summary)
        self.root.after(0, self.reset_button)
        
    def show_error(self, message):
        messagebox.showerror("Lỗi", message)
        self.reset_button()
        
    def update_result(self, text):
        self.txt_result.insert(tk.END, text)
        self.txt_result.see(tk.END)
        
    def reset_button(self):
        self.btn_check.config(state=tk.NORMAL, text="Bắt đầu kiểm tra")

if __name__ == "__main__":
    root = tk.Tk()
    app = PlagiarismCheckerApp(root)
    root.mainloop()
