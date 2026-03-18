import re

# 读取文件内容
with open('css.txt', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义正则表达式模式
pattern = r'href="(/oss/python/langchain/[^"]+)"[^>]*>'

# 查找所有匹配的链接
matches = re.findall(pattern, content)

# 打印提取的链接
print("提取的链接：")
for link in matches:
    print(link)

# 保存提取的链接到文件
with open('extracted_links.txt', 'w', encoding='utf-8') as f:
    for link in matches:
        f.write(link + '\n')

print(f"\n共提取 {len(matches)} 个链接，已保存到 extracted_links.txt 文件")