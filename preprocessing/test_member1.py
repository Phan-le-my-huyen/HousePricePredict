import unittest
import pandas as pd
from preprocessing import clean_data
from classify_data_v4 import classify_listing
from review_and_clean import get_matching_price, extract_prices
from finalize_member1 import deduplicate_reposts

class TestMember1(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(classify_listing("Bán nhà riêng 5 tỷ","Nhà 3 phòng")[0],"NHA_O")
        self.assertEqual(classify_listing("Cho thuê nhà nguyên căn","Nhà 3 phòng")[0],"LOAI")
        self.assertEqual(classify_listing("Nhà có ban công","Đẹp")[0],"KIEM_TRA")
        self.assertEqual(classify_listing("Bán căn hộ chung cư","Bán gấp")[0],"LOAI")
    def test_price(self):
        self.assertIsNone(get_matching_price("Bán nhà 5 tỷ","Nhà đẹp")[0])
        self.assertEqual(get_matching_price("Bán nhà 5 tỷ","Giá bán 5 tỷ")[0],5e9)
        self.assertEqual(extract_prices("giá 5 tỷ/m2"),[])
    def test_shorthand_prices(self):
        cases = {"7 tỷ 7":7.7e9, "5 tỷ 600":5.6e9, "4ty4":4.4e9,
                 "6tỷ59":6.59e9, "12,880 tỷ":12.88e9, "5 tỷ 600 triệu":5.6e9,
                 "5 tỷ 80m2":5e9, "5 tỷ 2 tầng":5e9}
        for text, price in cases.items():
            with self.subTest(text=text):
                self.assertEqual(extract_prices(text),[price])
        self.assertEqual(extract_prices("5 tỷ - 7 tỷ"),[])
        self.assertEqual(extract_prices("5 tỷ/m²"),[])
        self.assertEqual(get_matching_price("7 tỷ 7","7,7 tỷ")[0],7.7e9)
    def test_commercial_and_implicit_sale(self):
        self.assertEqual(classify_listing("Bán tòa nhà Sacombank 65 tỷ","")[0],"LOAI")
        self.assertEqual(classify_listing("Tòa nhà 6 tầng HĐ thuê 200tr","Bán nhà 60 tỷ")[0],"KIEM_TRA")
        self.assertEqual(classify_listing("Nhà phố 67m2, 2 tầng, 4ty4","Nhà đẹp")[0],"NHA_O")
        self.assertEqual(classify_listing("Nhà 4 tầng","Giá chỉ 8.9 tỷ sổ hồng")[0],"NHA_O")
        self.assertEqual(classify_listing("Nhà 4 tầng","Cho thuê nhà 20 triệu/tháng")[0],"KIEM_TRA")
        self.assertEqual(classify_listing("Bán nhà gần tòa nhà ABC","Nhà 3 phòng")[0],"NHA_O")
    def test_reposts(self):
        row = {"name":"Bán nhà", "description":"Nhà 3 phòng", "district_name":"7",
               "ward_name":"Tân Phú", "street_name":"A", "price":5e9, "area":50,
               "eligible":True, "review_reason":""}
        sample = pd.DataFrame([row, row, dict(row, street_name="B"), dict(row, name="Nhà đẹp")])
        result = deduplicate_reposts(sample)
        self.assertEqual(result.eligible.tolist(),[True,False,True,True])
    def test_preprocess(self):
        row = {"name":"Bán nhà","description":"Nhà đẹp","province_name":"Hồ Chí Minh",
               "property_type_name":"Nhà","district_name":"7","price":5e9,"area":50}
        rows = [row, dict(row,price=0),dict(row,province_name="Hà Nội"),
                dict(row,area=60),row]
        result, audit, rejected = clean_data(pd.DataFrame(rows), return_audit=True)
        self.assertEqual(len(result),2)
        self.assertEqual(audit["invalid_price_area"],1)
        self.assertEqual(audit["out_of_scope_raw"],1)
        self.assertEqual(audit["exact_duplicates"],1)
        self.assertEqual(len(rejected),2)

if __name__ == "__main__":
    unittest.main()
