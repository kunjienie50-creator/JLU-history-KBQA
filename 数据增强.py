import csv
import json
import random
from collections import defaultdict


def load_entities(csv_files):
    """加载实体词典"""
    entities = defaultdict(list)
    entity_types = ['人物', '事件', '年份', '组织机构']

    for i, entity_type in enumerate(entity_types):
        with open(csv_files[i], 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            entities[entity_type] = [row[0] for row in reader if row]

    return entities


def load_templates(template_file):
    """加载问题模板"""
    templates = []
    with open(template_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split('|')
            if len(parts) == 3:
                category_id, template_id, template = parts
                templates.append({
                    'category_id': int(category_id),
                    'template_id': int(template_id),
                    'template': template.strip()
                })
    return templates


def generate_data(templates, entities, samples_per_template=5):
    """生成训练数据"""
    data = []

    for template in templates:
        template_text = template['template']
        label = template['category_id']

        # 确定模板中需要替换的实体类型
        placeholders = []
        if '[人物]' in template_text:
            placeholders.append(('人物', entities['人物']))
        if '[事件]' in template_text:
            placeholders.append(('事件', entities['事件']))
        if '[年份]' in template_text:
            placeholders.append(('年份', entities['年份']))
        if '[组织机构]' in template_text:
            placeholders.append(('组织机构', entities['组织机构']))

        # 为每个模板生成指定数量的样本
        for _ in range(samples_per_template):
            replacements = {}
            for placeholder_type, entity_list in placeholders:
                if entity_list:  # 确保实体列表不为空
                    replacements[placeholder_type] = random.choice(entity_list)

            # 替换模板中的占位符
            generated_text = template_text
            for placeholder_type, replacement in replacements.items():
                generated_text = generated_text.replace(f'[{placeholder_type}]', replacement)

            data.append({
                'text': generated_text,
                'label': label
            })

    return data


def main():
    # 文件路径配置
    template_file = 'data/问题模板.txt'
    csv_files = [
        './data/人物词典.csv',
        './data/事件词典.csv',
        './data/年份词典.csv',
        './data/组织机构词典.csv'
    ]
    output_file = './测试集数据.json'

    # 加载数据
    entities = load_entities(csv_files)
    templates = load_templates(template_file)

    # 生成训练数据
    training_data = generate_data(templates, entities)

    # 保存为JSON文件
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(training_data, f, ensure_ascii=False, indent=2)

    print(f"训练数据已生成，共 {len(training_data)} 条，保存到 {output_file}")


if __name__ == '__main__':
    main()