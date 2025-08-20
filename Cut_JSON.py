import json

# Đường dẫn file gốc và file đích
input_file = 'daihoc.json'
output_file = 'daihoc_1_10.json'

# Đọc dữ liệu từ file JSON gốc
with open(input_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Cắt lấy 100 bản ghi đầu tiên
subset = data[:10]  # index 0–99

# Ghi vào file mới
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(subset, f, ensure_ascii=False, indent=2)

print(f"Đã lưu 100 bản ghi đầu tiên vào '{output_file}'")
