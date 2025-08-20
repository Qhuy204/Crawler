# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter


class CrawdatadaihocPipeline:
    """
    Pipeline để xử lý các item đã được scraped.
    Hiện tại, nó chỉ trả về item mà không có xử lý gì thêm.
    Bạn có thể thêm logic làm sạch, chuẩn hóa, hoặc lưu trữ dữ liệu vào database tại đây.
    """
    def process_item(self, item, spider):
        """
        Phương thức được gọi cho mỗi item được yield từ spider.
        """
        # Ví dụ: Bạn có thể thêm logic làm sạch dữ liệu tại đây
        # item['ten_nganh'] = item['ten_nganh'].upper()
        return item

