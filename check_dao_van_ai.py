import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import docx
from difflib import SequenceMatcher
import threading
import traceback
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def read_docx(file_path):
    try:
        doc = docx.Document(file_path)
        full_text = [para.text for para in doc.paragraphs if para.text.strip()]
        return '\n'.join(full_text)
    except Exception as e:
        return None

def chunk_text(text, max_words=150):
    words = text.split()
    chunks = []
    for i in range(0, len(words), max_words):
        chunks.append(" ".join(words[i:i + max_words]))
    return chunks

def similar_basic(a, b):
    # Thuật toán SequenceMatcher (Gestalt Pattern Matching)
    return SequenceMatcher(None, a, b).ratio() * 100

def similar_tfidf(target_text, source_text):
    # Sử dụng TF-IDF nhưng CẬP NHẬT CHỈ xét các CỤM TỪ DÀI (từ 4 đến 6 chữ liên tiếp)
    # Nếu chỉ xét 1-3 chữ, các từ phổ thông (là, và, của, thì, mà...) sẽ làm tăng % trùng lặp ảo.
    # Khi xét cụm 4-6 chữ, hai bài văn khác nhau gần như sẽ có tỷ lệ = 0%. Chỉ khi copy y hệt 1 cụm mới tính.
    vectorizer = TfidfVectorizer(ngram_range=(4, 6))
    try:
        tfidf_matrix = vectorizer.fit_transform([target_text, source_text])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return max(0.0, similarity * 100)
    except Exception:
        return 0.0

class PlagiarismCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Kiểm Tra Đạo Văn - Quét Hàng Loạt")
        self.root.geometry("900x780")
        
        self.target_path = ""
        self.source_dir = ""
        self.model = None
        self.check_mode = tk.StringVar(value="advanced")
        
        self.config_file = "config.json"
        
        self.create_widgets()
        self.load_history()
        
    def load_history(self):
        import json
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if "target_path" in data and os.path.exists(data["target_path"]):
                        self.target_path = data["target_path"]
                        self.lbl_target.config(text=self.target_path)
                    if "source_dir" in data and os.path.isdir(data["source_dir"]):
                        self.source_dir = data["source_dir"]
                        self.lbl_source.config(text=self.source_dir)
            except Exception:
                pass

    def save_history(self):
        import json
        data = {
            "target_path": self.target_path,
            "source_dir": self.source_dir
        }
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception:
            pass

    def create_widgets(self):
        frame_top = tk.Frame(self.root, padx=10, pady=10)
        frame_top.pack(fill=tk.X)
        
        # Chọn nguồn cần kiểm tra (File hoặc Folder)
        tk.Label(frame_top, text="Bài cần kiểm tra (Mới):", width=25, anchor='e').grid(row=0, column=0, padx=5, pady=5)
        self.lbl_target = tk.Label(frame_top, text="Chưa chọn", width=40, anchor='w', bg="white", relief="sunken")
        self.lbl_target.grid(row=0, column=1, padx=5, pady=5)
        
        frame_btn_target = tk.Frame(frame_top)
        frame_btn_target.grid(row=0, column=2, padx=5)
        tk.Button(frame_btn_target, text="Chọn 1 File", command=self.browse_target_file, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(frame_btn_target, text="Chọn Thư Mục", command=self.browse_target_dir, width=12).pack(side=tk.LEFT, padx=2)
        
        # Chọn kho nguồn
        tk.Label(frame_top, text="Kho bài đã đăng (Cũ):", width=25, anchor='e').grid(row=1, column=0, padx=5, pady=5)
        self.lbl_source = tk.Label(frame_top, text="Chưa chọn thư mục", width=40, anchor='w', bg="white", relief="sunken")
        self.lbl_source.grid(row=1, column=1, padx=5, pady=5)
        tk.Button(frame_top, text="Chọn Thư Mục Kho", command=self.browse_source_dir, width=25).grid(row=1, column=2, padx=5, pady=5)
        
        frame_opt = tk.LabelFrame(self.root, text="Tùy chọn Chế độ Kiểm tra", padx=10, pady=10)
        frame_opt.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Radiobutton(frame_opt, text="[Mức 1] Cơ bản (SequenceMatcher): Tìm chữ copy y hệt nối tiếp nhau.", variable=self.check_mode, value="basic", font=("Arial", 10)).pack(anchor='w', pady=2)
        tk.Radiobutton(frame_opt, text="[Mức 2] Nâng cao (TF-IDF & N-grams): Tốc độ chớp nhoáng, phát hiện copy xáo trộn câu/đoạn.", variable=self.check_mode, value="advanced", font=("Arial", 10, "bold"), fg="blue").pack(anchor='w', pady=2)
        tk.Radiobutton(frame_opt, text="[Mức 3] Thông minh (AI Deep Learning): Chậm hơn, hiểu ý nghĩa, phát hiện viết lại bằng từ đồng nghĩa.", variable=self.check_mode, value="ai", font=("Arial", 10)).pack(anchor='w', pady=2)
        
        self.btn_check = tk.Button(self.root, text="Bắt đầu kiểm tra", command=self.start_checking, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
        self.btn_check.pack(pady=10)
        
        frame_result = tk.LabelFrame(self.root, text="Kết quả", padx=10, pady=10)
        frame_result.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(frame_result)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.txt_result = tk.Text(frame_result, height=15, yscrollcommand=scrollbar.set, font=("Consolas", 10))
        self.txt_result.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.txt_result.yview)

    def browse_target_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Word Documents", "*.docx")])
        if file_path:
            self.target_path = file_path
            self.lbl_target.config(text=file_path)
            self.save_history()
            
    def browse_target_dir(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.target_path = dir_path
            self.lbl_target.config(text=dir_path)
            self.save_history()
            
    def browse_source_dir(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.source_dir = dir_path
            self.lbl_source.config(text=dir_path)
            self.save_history()
            
    def start_checking(self):
        if not self.target_path:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn File hoặc Thư mục cần kiểm tra.")
            return
        if not self.source_dir:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn thư mục Kho bài đã đăng.")
            return
            
        self.btn_check.config(state=tk.DISABLED, text="Đang xử lý...")
        self.txt_result.delete(1.0, tk.END)
        self.txt_result.insert(tk.END, f"=== BẮT ĐẦU QUÁ TRÌNH KIỂM TRA ===\n")
        
        threading.Thread(target=self.process_checking, daemon=True).start()
        
    def load_ai_model(self):
        if self.model is None:
            self.root.after(0, self.update_result, "[Hệ thống] Đang tải AI 'paraphrase-multilingual-MiniLM-L12-v2'...\n")
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
            self.root.after(0, self.update_result, "[Hệ thống] Đã tải xong AI!\n")

    def process_checking(self):
        try:
            mode = self.check_mode.get()
            
            # 1. Thu thập danh sách bài viết mục tiêu (Target)
            if os.path.isfile(self.target_path):
                targets = [self.target_path]
            else:
                targets = [os.path.join(self.target_path, f) for f in os.listdir(self.target_path) if f.lower().endswith('.docx')]
                
            if not targets:
                self.root.after(0, self.update_result, "Không có file .docx nào ở mục cần kiểm tra.\n")
                return
                
            # 2. Đọc Kho bài (Source) vào RAM để tăng tốc
            source_files = [f for f in os.listdir(self.source_dir) if f.lower().endswith('.docx')]
            if not source_files:
                self.root.after(0, self.update_result, "Thư mục kho nguồn không có file .docx.\n")
                return
                
            self.root.after(0, self.update_result, f"Đang nạp {len(source_files)} bài từ kho nguồn vào bộ nhớ...\n")
            source_texts = {}
            for fname in source_files:
                fpath = os.path.join(self.source_dir, fname)
                txt = read_docx(fpath)
                if txt and txt.strip():
                    source_texts[fname] = txt
                    
            # 3. Cache AI Embeddings nếu dùng Mức 3 (Tối ưu O(N+M))
            source_embeddings_cache = {}
            if mode == "ai":
                self.load_ai_model()
                self.root.after(0, self.update_result, "Đang mã hóa AI cho các bài nguồn (chỉ làm 1 lần, chờ chút nhé)...\n")
                for fname, txt in source_texts.items():
                    chunks = chunk_text(txt)
                    if chunks:
                        source_embeddings_cache[fname] = self.model.encode(chunks, convert_to_tensor=True)
            
            self.root.after(0, self.update_result, f"==== BẮT ĐẦU SO SÁNH {len(targets)} BÀI MỚI ====\n\n")
            
            from sentence_transformers import util
            import torch
            
            # 4. Vòng lặp so sánh
            for target_file in targets:
                target_name = os.path.basename(target_file)
                target_text = read_docx(target_file)
                if not target_text or not target_text.strip():
                    self.root.after(0, self.update_result, f"[-] Bỏ qua {target_name} (File rỗng/Lỗi)\n")
                    continue
                    
                target_embeddings = None
                if mode == "ai":
                    target_chunks = chunk_text(target_text)
                    if not target_chunks: continue
                    target_embeddings = self.model.encode(target_chunks, convert_to_tensor=True)
                    
                results = []
                for src_name, src_text in source_texts.items():
                    similarity = 0.0
                    if mode == "ai":
                        if target_embeddings is not None and src_name in source_embeddings_cache:
                            cos_scores = util.cos_sim(target_embeddings, source_embeddings_cache[src_name])
                            max_scores, _ = torch.max(cos_scores, dim=1)
                            similarity = max(0.0, torch.mean(max_scores).item() * 100)
                    elif mode == "advanced":
                        similarity = similar_tfidf(target_text, src_text)
                    else:
                        similarity = similar_basic(target_text, src_text)
                        
                    results.append((src_name, similarity))
                    
                results.sort(key=lambda x: x[1], reverse=True)
                
                # Trình bày kết quả
                if len(targets) == 1:
                    # In chi tiết nếu chỉ kiểm tra 1 file
                    summary = f"BÁO CÁO ĐẠO VĂN ({mode.upper()}):\n"
                    if results:
                        summary += f">> Bài giống nhất: {results[0][0]}\n"
                        summary += f">> Tỷ lệ: {results[0][1]:.2f}%\n\nTOP 15 BÀI GIỐNG NHẤT:\n"
                        for i in range(min(15, len(results))):
                            summary += f"  {i+1}. {results[i][0]}: {results[i][1]:.2f}%\n"
                    self.root.after(0, self.update_result, summary)
                else:
                    # In ngắn gọn nếu kiểm tra nhiều file
                    if results:
                        self.root.after(0, self.update_result, f"[+] {target_name}:\n")
                        self.root.after(0, self.update_result, f"   -> Giống nhất: {results[0][0]} ({results[0][1]:.2f}%)\n")
                        if len(results) > 1:
                            self.root.after(0, self.update_result, f"   -> Hạng 2: {results[1][0]} ({results[1][1]:.2f}%)\n")
                        self.root.after(0, self.update_result, "-"*40 + "\n")
            
            self.root.after(0, self.update_result, "\nHOÀN TẤT KIỂM TRA!\n")
            
        except Exception as e:
            err_msg = traceback.format_exc()
            self.root.after(0, self.update_result, f"\n[!] Có lỗi xảy ra:\n{err_msg}\n")
        finally:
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
