import csv
import re

input_file = input('請輸入 CSV 檔案名稱 (不含副檔名): ') + '.csv'  # 輸入 CSV 檔案名稱
output_file = f'{input_file}'.replace('.csv', '_district.csv')  # 輸出檔案名稱

def extract_district(address):
    # 假設格式為「台北市XX區...」
    match = re.search(r'(台北市|臺北市|新北市)(\S+區)', address)
    if match:
        return match.group(2)
    return ''

def clean_address(address):
    # 只保留到門牌號前（含號），例如「台北市中正區忠孝東路一段1號」
    match = re.match(r'^(.+?號)', address)
    if match:
        return match.group(1)
    return address

def to_halfwidth(text):
    # 將全形字元轉換為半形
    return ''.join(
        chr(ord(char) - 0xFEE0) if 0xFF01 <= ord(char) <= 0xFF5E else
        '\u0020' if char == '\u3000' else char
        for char in text
    )

with open(input_file, 'r', encoding='utf-8-sig') as infile, \
     open(output_file, 'w', encoding='utf-8', newline='') as outfile:
    reader = csv.DictReader(infile)
    fieldnames = reader.fieldnames + ['行政區']
    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()
    for row in reader:
        address = to_halfwidth(row['地址'])
        row['行政區'] = extract_district(address)
        row['地址'] = clean_address(address)
        writer.writerow(row)

print('已完成，檔案儲存為', output_file)