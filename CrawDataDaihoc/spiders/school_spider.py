# tuyensinh247_crawler/spiders/school_spider.py

import scrapy
import re
import json
from ..items import SchoolItem


class SchoolSpider(scrapy.Spider):
    """
    Spider để crawl thông tin tuyển sinh từ tuyensinh247.com.
    Bắt đầu bằng cách gọi API tìm kiếm trường, sau đó duyệt qua từng trang chi tiết
    của trường để lấy thông tin đề án tuyển sinh, danh sách ngành và điểm chuẩn.
    """
    name = "school_spider"  # Tên của spider, dùng để chạy lệnh crawl
    allowed_domains = ["diemthi.tuyensinh247.com"]  # Chỉ crawl các URL thuộc domain này
    api_search_url = "https://diemthi.tuyensinh247.com/api/school/search?q="  # API tìm kiếm trường
    base_url = "https://diemthi.tuyensinh247.com"  # Base URL của website
    record_counter = 0  # Biến đếm số lượng bản ghi đã xử lý

    # Cấu hình tùy chỉnh cho spider này
    custom_settings = {
        'HTTPERROR_ALLOWED_CODES': [404, 500],  # Cho phép xử lý các mã lỗi HTTP này
    }

    def start_requests(self):
        """
        Phương thức khởi tạo các request đầu tiên cho spider.
        Ở đây, chúng ta gửi một request đến API tìm kiếm để lấy danh sách các trường.
        """
        self.logger.info(f"Bắt đầu crawl từ API tìm kiếm: {self.api_search_url}")
        yield scrapy.Request(
            url=self.api_search_url,
            callback=self.parse_api_search_results,  # Hàm callback để xử lý phản hồi
            headers={'Content-Type': 'application/json'}  # Đặt header để nhận JSON
        )

    def parse_api_search_results(self, response):
        """
        Xử lý phản hồi từ API tìm kiếm trường.
        Trích xuất danh sách trường và tạo request đến trang chi tiết của từng trường.
        """
        self.logger.info(f"Đang xử lý phản hồi từ API tìm kiếm: {response.url}")
        try:
            data = json.loads(response.text)
            if data.get('success') and data.get('data'):
                schools = data['data']
                self.logger.info(f"Tìm thấy {len(schools)} trường từ API.")
                for school_data in schools:
                    if school_data.get('code') and school_data.get('alias'):
                        # Tạo URL đến trang đề án tuyển sinh của từng trường
                        detail_url = f"{self.base_url}/de-an-tuyen-sinh/{school_data['alias']}-{school_data['code']}.html"
                        yield scrapy.Request(
                            url=detail_url,
                            callback=self.parse_school_detail,  # Hàm callback để xử lý trang chi tiết
                            meta={  # Truyền dữ liệu API ban đầu qua meta để sử dụng sau này
                                'api_school_id': school_data.get('id'),
                                'api_school_code': school_data.get('code'),
                                'api_school_name': school_data.get('name')
                            }
                        )
        except json.JSONDecodeError:
            self.logger.error(f"Lỗi giải mã JSON từ API tìm kiếm: {response.text[:500]}...")
        except Exception as e:
            self.logger.error(f"Lỗi không xác định khi xử lý API tìm kiếm: {e}")

    def parse_school_detail(self, response):
        """
        Xử lý trang chi tiết đề án tuyển sinh của từng trường.
        Trích xuất thông tin cơ bản, thông tin ngành đào tạo, phương thức xét tuyển, học phí, học bổng.
        Sau đó, tạo request đến API điểm chuẩn để lấy dữ liệu điểm.
        """
        self.logger.info(f"Đang xử lý trang chi tiết trường: {response.url}")
        item = SchoolItem()
        self.record_counter += 1
        item['record_id'] = self.record_counter
        item['ma_truong'] = response.meta.get('api_school_code')
        item['ten_viet_tat'] = item['ma_truong']  # Tên viết tắt thường là mã trường
        item['url_chi_tiet'] = response.url

        # Khởi tạo các trường mới để tránh KeyError nếu không tìm thấy dữ liệu
        item['diem_chuan_cac_nam'] = []
        item['nganh_dao_tao_chi_tiet'] = []
        item['phuong_thuc_tuyen_sinh_chi_tiet'] = None
        item['hoc_phi_chung'] = None
        item['chinh_sach_hoc_bong'] = None
        item['links_pdf_de_an'] = []

        # Trích xuất tên trường từ tiêu đề trang
        full_title_text = response.css('h1.head_content__title::text').getall()
        cleaned_parts = [part.strip() for part in full_title_text if part.strip()]
        # Loại bỏ các phần không phải tên trường (ví dụ: "Đề án tuyển sinh", năm)
        final_name_parts = [p for p in cleaned_parts if "Đề án tuyển sinh" not in p and not re.match(r'\d{4}', p)]
        item['ten_truong'] = " ".join(final_name_parts).strip() or response.meta.get('api_school_name')

        # Trích xuất thông tin cơ bản từ danh sách (ul li)
        for li in response.css('div.description__basic-info ul li'):
            label_strong = li.css('strong::text').get('').strip().replace(':', '')
            value = "".join(li.css('::text').getall()).replace(label_strong, '').strip()
            if "Tên tiếng Anh" in label_strong:
                item['ten_tieng_anh'] = value
            elif "Địa chỉ" in label_strong:
                item['dia_chi'] = value
            elif "Website" in label_strong:
                item['website'] = li.css('a::attr(href)').get()
            elif "Fanpage" in label_strong:
                item['fanpage'] = li.css('a::attr(href)').get()

        # --- LOGIC MỚI: Trích xuất thông tin ngành đào tạo chi tiết ---
        item['nganh_dao_tao_chi_tiet'] = self._parse_major_table(response)

        # --- LOGIC MỚI: Trích xuất thông tin về phương thức tuyển sinh chung, học phí, học bổng, link PDF ---
        # Các selector dưới đây là giả định và cần được kiểm tra kỹ trên trang web thực tế.

        # Phương thức tuyển sinh chi tiết (thường nằm trong div#phuong-thuc-xet-tuyen)
        # Lấy toàn bộ nội dung HTML của phần này để xử lý hoặc lưu trữ dưới dạng text thô
        phuong_thuc_section_html = response.css('div#phuong-thuc-xet-tuyen div.index-content__sub-content').get()
        if phuong_thuc_section_html:
            # Bạn có thể muốn làm sạch HTML hoặc chỉ lấy text từ đây
            item['phuong_thuc_tuyen_sinh_chi_tiet'] = phuong_thuc_section_html.strip()

        # Học phí chung (thường nằm trong div#hoc-phi)
        hoc_phi_paragraphs = response.css('div#hoc-phi div.index-content__sub-content p::text').getall()
        if hoc_phi_paragraphs:
            item['hoc_phi_chung'] = " ".join([t.strip() for t in hoc_phi_paragraphs if t.strip()])

        # Chính sách học bổng (thường nằm trong div#hoc-bong)
        hoc_bong_paragraphs = response.css('div#hoc-bong div.index-content__sub-content p::text').getall()
        if hoc_bong_paragraphs:
            item['chinh_sach_hoc_bong'] = " ".join([t.strip() for t in hoc_bong_paragraphs if t.strip()])

        # Links PDF đề án (tìm tất cả các thẻ <a> có href chứa '.pdf')
        pdf_links = response.css('a[href*=".pdf"]::attr(href)').getall()
        if pdf_links:
            item['links_pdf_de_an'] = [response.urljoin(link) for link in pdf_links]  # Chuyển đổi sang URL tuyệt đối

        school_id = response.meta.get('api_school_id')
        if not school_id:
            self.logger.warning(
                f"Không tìm thấy School ID cho trường '{item['ten_truong']}'. Sẽ không fetch điểm chuẩn.")
            yield item  # Vẫn yield item dù không có điểm chuẩn
            return

        # --- GỌI API ĐIỂM CHUẨN VÀ HOÀN TẤT ITEM ---
        score_api_url = f"https://diemthi.tuyensinh247.com/api/common/cutoff-score?school_id={school_id}"
        self.logger.info(f"Đang lấy TẤT CẢ điểm chuẩn cho '{item['ten_truong']}' từ API: {score_api_url}")

        yield scrapy.Request(
            url=score_api_url,
            callback=self.parse_scores_and_finalize,  # Hàm callback để xử lý điểm chuẩn và hoàn tất item
            errback=self.handle_score_api_error,  # Hàm xử lý lỗi nếu API điểm chuẩn thất bại
            meta={'item': item}  # Truyền item hiện tại qua meta để cập nhật
        )

    def handle_score_api_error(self, failure):
        """
        Xử lý lỗi khi gọi API điểm chuẩn.
        """
        item = failure.request.meta['item']
        self.logger.error(
            f"Không thể lấy dữ liệu điểm chuẩn cho trường '{item.get('ten_truong')}'. URL: {failure.request.url}. Lý do: {failure.value}. Hoàn tất item.")
        yield item  # Vẫn yield item để không mất dữ liệu đã crawl

    def parse_scores_and_finalize(self, response):
        """
        Xử lý phản hồi từ API điểm chuẩn và hoàn tất item.
        """
        item = response.meta['item']

        try:
            api_data = json.loads(response.text)
            if not (api_data.get('success') and isinstance(api_data.get('data'), list)):
                self.logger.warning(f"API điểm chuẩn trả về định dạng không hợp lệ cho URL: {response.url}")
                yield item
                return

            all_scores = api_data.get('data', [])
            if not all_scores:
                self.logger.info(f"API điểm chuẩn không có dữ liệu cho trường '{item['ten_truong']}'.")
                yield item
                return

            self.logger.info(f"Tìm thấy tổng cộng {len(all_scores)} mục điểm chuẩn cho trường '{item['ten_truong']}'.")

            # Gộp dữ liệu điểm chuẩn theo năm và phương thức xét tuyển
            for score_data in all_scores:
                year = score_data.get('year')
                method_name = score_data.get('admission_name', 'Không xác định')
                if not year: continue

                # Tìm hoặc tạo entry cho năm
                year_entry = next((y for y in item['diem_chuan_cac_nam'] if y['nam'] == year), None)
                if not year_entry:
                    year_entry = {'nam': year, 'phuong_thuc_xet_tuyen': []}
                    item['diem_chuan_cac_nam'].append(year_entry)

                # Tìm hoặc tạo entry cho phương thức xét tuyển trong năm đó
                method_entry = next(
                    (m for m in year_entry['phuong_thuc_xet_tuyen'] if m['ten_phuong_thuc'] == method_name), None)
                if not method_entry:
                    method_entry = {'ten_phuong_thuc': method_name, 'danh_sach_nganh': []}
                    year_entry['phuong_thuc_xet_tuyen'].append(method_entry)

                # Chỉ lấy các trường thông tin được yêu cầu từ score_data
                nganh_info = {
                    "school_id": score_data.get('school_id'),
                    "school_admission_id": score_data.get('school_admission_id'),
                    "admission_name": score_data.get('admission_name'),
                    "year": score_data.get('year'),
                    "code": score_data.get('code'),
                    "name": score_data.get('name'),
                    "block": score_data.get('block'),
                    "mark": score_data.get('mark'),
                    "mark_type": score_data.get('mark_type'),
                    "introtext": score_data.get('introtext'),
                    "status_mark": score_data.get('status_mark'),
                }
                method_entry['danh_sach_nganh'].append(nganh_info)

        except (json.JSONDecodeError, AttributeError) as e:
            self.logger.error(f"Lỗi khi xử lý JSON điểm chuẩn từ {response.url}. Lỗi: {e}")

        self.logger.info(f"YIELDING ITEM: Hoàn tất item cho trường: '{item['ten_truong']}' ({item['record_id']})")
        yield item  # Hoàn tất và yield item sau khi đã có đầy đủ thông tin

    def _parse_major_table(self, response):
        """
        Phân tích bảng ngành đào tạo từ phản hồi HTML.
        Xử lý cả phiên bản 'pc-table' (desktop) và 'mobile', ưu tiên desktop.
        """
        majors_data = []
        current_program_type = "Chương trình Chuẩn"  # Loại chương trình mặc định

        # Ưu tiên parse bảng PC (desktop) vì cấu trúc rõ ràng hơn
        pc_table = response.css('div.major-table.pc-table table')
        if pc_table:
            rows = pc_table.css('tbody tr')
            i = 0
            while i < len(rows):
                row = rows[i]

                # Check for group-name row (e.g., "I. Chương trình Chuẩn")
                if row.css('tr.group-name'):
                    program_type_text = row.css('b::text').get()
                    if program_type_text:
                        current_program_type = program_type_text.strip()
                    self.logger.debug(f"Đang xử lý chương trình: {current_program_type}")
                    i += 1  # Move to the next row after the group header
                    continue

                # Assume this is the first row of a major entry (with rowspan)
                major_info = {}
                major_info['chuong_trinh'] = current_program_type

                # Extract STT, Mã ngành, Tên ngành, Chỉ tiêu from the first row's TDs
                # These TDs have rowspan="2"
                stt = row.css('td:nth-child(1)::text').get()
                ma_nganh = row.css('td:nth-child(2)::text').get()
                ten_nganh = row.css('td:nth-child(3)::text').get()
                # Correctly extract chi_tieu from td:nth-child(4) of the first row
                chi_tieu = row.css('td:nth-child(4)::text').get()

                major_info['stt'] = stt.strip() if stt else None
                major_info['ma_nganh'] = ma_nganh.strip() if ma_nganh else None
                # Loại bỏ ký tự &nbsp; và khoảng trắng thừa trong tên ngành
                major_info['ten_nganh'] = ten_nganh.replace('\xa0', ' ').strip() if ten_nganh else None
                major_info['chi_tieu'] = chi_tieu.strip() if chi_tieu else None  # This should be the number

                # Extract the first part of admission methods from td:nth-child(5) of the current row
                phuong_thuc_part1 = row.css('td:nth-child(5) span.ant-tag::text').getall()

                # Initialize to_hop_list
                to_hop_list = []

                # The second row of the major entry contains the rest of the methods and the to_hop
                if i + 1 < len(rows):
                    next_row = rows[i + 1]

                    # Extract the second part of admission methods from td:nth-child(1) of the next row
                    phuong_thuc_part2 = next_row.css('td:nth-child(1) span.ant-tag::text').getall()

                    # Combine and clean admission methods
                    phuong_thuc_combined = phuong_thuc_part1 + phuong_thuc_part2
                    major_info['phuong_thuc_xet_tuyen'] = [tag.strip() for tag in phuong_thuc_combined if tag.strip()]

                    # Extract to_hop from td:nth-child(2) of the next row (this is the correct location for to_hop)
                    to_hop_text = next_row.css('td:nth-child(2)::text').get()
                    if to_hop_text:
                        to_hop_list = [th.strip() for th in to_hop_text.split(';') if th.strip()]
                    major_info['to_hop'] = to_hop_list

                    i += 2  # Move past both rows of this major entry
                else:
                    # Fallback if there's no second row (shouldn't happen for these table types)
                    major_info['phuong_thuc_xet_tuyen'] = [tag.strip() for tag in phuong_thuc_part1 if tag.strip()]
                    major_info['to_hop'] = []
                    i += 1  # Only move past the current row

                if major_info.get('ma_nganh') or major_info.get('ten_nganh'):
                    majors_data.append(major_info)
        else:
            # Mobile parsing logic - needs to be checked carefully as well.
            # The mobile structure is different, let's refine it based on the provided snippet.
            self.logger.info("Không tìm thấy bảng ngành PC, đang cố gắng parse bảng ngành mobile.")
            mobile_content_blocks = response.css('div.mobile > div')
            for block in mobile_content_blocks:
                if block.css('h3'):
                    program_type_text = block.css('h3::text').get()
                    if program_type_text:
                        current_program_type = program_type_text.strip()
                        self.logger.debug(f"Đang xử lý chương trình (mobile): {current_program_type}")
                elif block.css('div.card_branch__school_info'):
                    section = block
                    major_info = {}
                    major_info['chuong_trinh'] = current_program_type

                    title_school = section.css('p.title_school::text').get()
                    if title_school:
                        major_info['ten_nganh'] = re.sub(r'^\d+\.\s*', '', title_school).replace('\xa0', ' ').strip()

                    mobile_row_items = section.css('div.mobile-row-item p')

                    # Initialize fields for mobile parsing
                    major_info['ma_nganh'] = None
                    major_info['chi_tieu'] = None
                    major_info['phuong_thuc_xet_tuyen'] = []
                    major_info['to_hop'] = []

                    for p_tag in mobile_row_items:
                        text_content = p_tag.css('::text').getall()
                        full_text = "".join(text_content).strip()

                        if 'Mã ngành:' in full_text:
                            major_info['ma_nganh'] = full_text.replace('• Mã ngành:', '').strip()
                        elif 'Chỉ tiêu:' in full_text:
                            major_info['chi_tieu'] = full_text.replace('• Chỉ tiêu:', '').strip()
                        elif 'Phương thức xét tuyển:' in full_text:
                            phuong_thuc_tags = p_tag.css('span.ant-tag::text').getall()
                            major_info['phuong_thuc_xet_tuyen'] = [tag.strip() for tag in phuong_thuc_tags if
                                                                   tag.strip()]
                        elif 'Tổ hợp:' in full_text:
                            to_hop_text = full_text.replace('• Tổ hợp:', '').strip()
                            major_info['to_hop'] = [th.strip() for th in to_hop_text.split(';') if
                                                    th.strip()] if to_hop_text else []

                    if major_info.get('ten_nganh'):
                        majors_data.append(major_info)

        return majors_data

