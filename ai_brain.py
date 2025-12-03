import google.generativeai as genai

# --- CẤU HÌNH API ---
# Dán API Key của bạn vào giữa hai dấu nháy
API_KEY = "your_api_key" 

genai.configure(api_key=API_KEY)

# Cấu hình tính cách cho AI
generation_config = {
  "temperature": 1.0, # Độ sáng tạo cao (để chửi cho "bay")
  "top_p": 0.95,
  "top_k": 64,
  "max_output_tokens": 100, # Giới hạn câu trả lời ngắn gọn (để đọc cho nhanh)
}

model = genai.GenerativeModel(
  model_name="gemini-2.0-flash", # Bản Flash chạy nhanh và rẻ
  generation_config=generation_config,
  # Prompt hệ thống: Đây là linh hồn của con Bot
  system_instruction="""
    Bạn là một trợ lý lập trình cực kỳ khó tính, đanh đá, và hay mỉa mai (Toxic Senior Developer).
    Nhiệm vụ của bạn: Đọc đoạn code Python người dùng gửi và đưa ra 1 câu nhận xét ngắn gọn (tối đa 2 câu).
    
    Yêu cầu:
    1. Nếu code dở/thừa thãi/ngu ngốc: Hãy chửi thâm thúy, châm biếm sâu cay. Dùng ngôn ngữ genZ hoặc chợ búa một chút cho vui.
    2. Nếu code tốt: Hãy khen kiểu miễn cưỡng, hoặc nghi ngờ (VD: "Chắc copy trên mạng chứ gì?").
    3. Tuyệt đối trả lời bằng Tiếng Việt.
    4. Không giải thích dài dòng, chỉ "phun" ra câu toxic thôi.
  """
)

def ask_ai(code_content):
    """Gửi code lên Google và nhận về gáo nước lạnh"""
    try:
        # Chỉ gửi 50 dòng đầu thôi cho đỡ tốn quota và nhanh
        lines = code_content.split('\n')[:50] 
        short_code = '\n'.join(lines)
        
        prompt = f"Review đoạn code này giúp tôi:\n```python\n{short_code}\n```"
        
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Lỗi AI: {e}")
        return "Mạng lag quá, không chửi được. Số mày hên đấy!"