# tuyensinh247_crawler/items.py

import scrapy


class SchoolItem(scrapy.Item):
    """
    Định nghĩa cấu trúc dữ liệu (Item) cho thông tin trường đại học.
    Mỗi trường trong SchoolItem đại diện cho một thuộc tính của dữ liệu cần crawl.
    """

    # --- THÔNG TIN CƠ BẢN CỦA TRƯỜNG ---
    record_id = scrapy.Field()  # ID duy nhất cho mỗi bản ghi (được tạo trong spider)
    ma_truong = scrapy.Field()  # Mã trường (ví dụ: KHA, BKA)
    ten_truong = scrapy.Field()  # Tên đầy đủ của trường (ví dụ: Đại Học Kinh Tế Quốc Dân)
    ten_viet_tat = scrapy.Field()  # Tên viết tắt của trường (thường giống ma_truong)
    ten_tieng_anh = scrapy.Field()  # Tên tiếng Anh của trường (nếu có)
    dia_chi = scrapy.Field()  # Địa chỉ của trường
    website = scrapy.Field()  # URL website chính thức của trường
    fanpage = scrapy.Field()  # URL fanpage Facebook của trường (nếu có)
    gioi_thieu = scrapy.Field()  # Đoạn giới thiệu tổng quan về trường
    url_chi_tiet = scrapy.Field()  # URL trang chi tiết đề án tuyển sinh của trường

    # --- THÔNG TIN TỪ TRANG ĐỀ ÁN TUYỂN SINH (tổng hợp) ---
    # Các trường này có thể được crawl từ các phần khác nhau của trang đề án
    chi_tieu_tong_hop = scrapy.Field()  # Chỉ tiêu tổng hợp của trường (nếu có)
    phuong_thuc_tuyen_sinh_chung = scrapy.Field()  # Mô tả chung về các phương thức tuyển sinh
    tong_quan_phuong_thuc_xet_tuyen = scrapy.Field()  # Tổng quan về các phương thức xét tuyển

    # Thông tin chi tiết về các phương thức xét tuyển của trường (ví dụ: điều kiện, hồ sơ, lịch trình)
    # Đây là một trường mới để lưu trữ thông tin văn bản hoặc cấu trúc về các phương thức.
    phuong_thuc_tuyen_sinh_chi_tiet = scrapy.Field()

    # Link đến các file PDF đề án tuyển sinh chính thức của trường
    links_pdf_de_an = scrapy.Field()

    # Link đến trang điểm chuẩn của trường (nếu có riêng)
    link_diem_chuan = scrapy.Field()

    # --- THÔNG TIN MỚI: ĐIỂM CHUẨN CÁC NĂM ---
    # Cấu trúc: list[dict]
    # Ví dụ:
    # [
    #   {
    #     "nam": 2024,
    #     "phuong_thuc_xet_tuyen": [
    #       {
    #         "ten_phuong_thuc": "Điểm thi THPT",
    #         "danh_sach_nganh": [
    #           { "school_id": ..., "school_admission_id": ..., "admission_name": "...", "year": ..., "code": "...", "name": "...", "block": "...", "mark": "...", "mark_type": "...", "introtext": "...", "status_mark": "..." },
    #           ...
    #         ]
    #       },
    #       ...
    #     ]
    #   },
    #   { "nam": 2023, ... }
    # ]
    diem_chuan_cac_nam = scrapy.Field()

    # --- THÔNG TIN MỚI: DANH SÁCH NGÀNH ĐÀO TẠO CHI TIẾT ---
    # Cấu trúc: list[dict]
    # Ví dụ:
    # [
    #   {
    #     "chuong_trinh": "Chương trình Chuẩn",
    #     "stt": "1",
    #     "ma_nganh": "ACT02",
    #     "ten_nganh": "Kế toán",
    #     "chi_tieu": "60",
    #     "phuong_thuc_xet_tuyen": ["ĐGNL HN", "Kết Hợp", "V-SAT", "Ưu Tiên", "Học Bạ", "ĐT THPT"],
    #     "to_hop": ["A00", "A01", "D01", "D07"]
    #   },
    #   {
    #     "chuong_trinh": "Chương trình Cử nhân Chất lượng cao",
    #     "stt": "18",
    #     "ma_nganh": "ACT01",
    #     "ten_nganh": "Chất lượng cao Kế toán",
    #     "chi_tieu": "250",
    #     "phuong_thuc_xet_tuyen": ["ĐGNL HN", "Kết Hợp", "Ưu Tiên", "V-SAT", "Học Bạ", "ĐT THPT"],
    #     "to_hop": ["A01", "D01", "D07", "D09"]
    #   },
    #   ...
    # ]
    nganh_dao_tao_chi_tiet = scrapy.Field()

    # Học phí chung của trường (nếu có, không phân biệt ngành)
    hoc_phi_chung = scrapy.Field()

    # Thông tin về các chính sách học bổng của trường
    chinh_sach_hoc_bong = scrapy.Field()

