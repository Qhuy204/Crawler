# tuyensinh247_crawler/settings.py

# Tên của bot Scrapy của bạn
BOT_NAME = "CrawDataDaihoc"

# Danh sách các module chứa spider của bạn
SPIDER_MODULES = ["CrawDataDaihoc.spiders"]
# Module mới sẽ chứa các spider được tạo sau này
NEWSPIDER_MODULE = "CrawDataDaihoc.spiders"

# Cài đặt User-Agent để giả lập trình duyệt, giúp tránh bị chặn
# Bạn có thể thay thế bằng User-Agent của trình duyệt bạn đang dùng để tăng tính "thật"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Quan trọng: Vô hiệu hóa ROBOTSTXT_OBEY.
# Hãy hiểu rõ rằng việc này có thể vi phạm điều khoản dịch vụ của trang web.
# Luôn cân nhắc đạo đức và pháp lý khi vô hiệu hóa robots.txt.
ROBOTSTXT_OBEY = False

# Giới hạn tốc độ crawl để tránh gây quá tải cho máy chủ của website.
# Thời gian chờ (tính bằng giây) giữa các yêu cầu tải xuống từ cùng một trang web.
# 0.5 giây là một mức khởi đầu tốt, bạn có thể tăng lên 1, 2 giây nếu gặp lỗi 429 (Too Many Requests).
DOWNLOAD_DELAY = 0.5

# Cấu hình nơi lưu trữ output. Dữ liệu sẽ được lưu vào file daihoc.json.
FEEDS = {
    'daihoc.json': {
        'format': 'json', # Định dạng JSON
        'encoding': 'utf8', # Mã hóa UTF-8 để hỗ trợ tiếng Việt
        'store_empty': False, # Không lưu các item rỗng
        'overwrite': True, # Ghi đè file nếu đã tồn tại
    }
}

# Cấu hình AutoThrottle để tự động điều chỉnh tốc độ crawl.
# AUTO_THROTTLE_ENABLED = True
# AUTO_THROTTLE_START_DELAY = 1.0 # Thời gian chờ khởi tạo khi bật AutoThrottle
# AUTO_THROTTLE_MAX_DELAY = 60.0 # Thời gian chờ tối đa khi tải chậm
# AUTO_THROTTLE_TARGET_CONCURRENCY = 1.0 # Số yêu cầu đồng thời mục tiêu (số Request trên giây)

# Số yêu cầu đồng thời tối đa mà Scrapy sẽ thực hiện.
# CONCURRENT_REQUESTS = 16

# Số yêu cầu đồng thời tối đa cho mỗi domain.
# CONCURRENT_REQUESTS_PER_DOMAIN = 8

# Tăng timeout nếu website phản hồi chậm
# DOWNLOAD_TIMEOUT = 180

# Cấu hình Logging để dễ dàng theo dõi quá trình crawl
LOG_LEVEL = 'INFO' # Đặt 'DEBUG' để xem chi tiết hơn các hoạt động của spider
# LOG_FILE = 'scrapy.log' # Lưu log vào file thay vì in ra console

# Cấu hình Middleware nếu có
# SPIDER_MIDDLEWARES = {
#    "CrawDataDaihoc.middlewares.CrawdatadaihocSpiderMiddleware": 543,
# }
# DOWNLOADER_MIDDLEWARES = {
#    "CrawDataDaihoc.middlewares.CrawdatadaihocDownloaderMiddleware": 543,
# }

# Cấu hình Pipeline nếu có
# ITEM_PIPELINES = {
#    "CrawDataDaihoc.pipelines.CrawdatadaihocPipeline": 300,
# }
