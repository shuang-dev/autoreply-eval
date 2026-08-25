#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import re
from collections import defaultdict


def load_data():
    """加载并合并两个JSON文件"""
    with open('auto_replies.json', 'r', encoding='utf-8') as f:
        auto = json.load(f)
    with open('human_ref.json', 'r', encoding='utf-8') as f:
        human = json.load(f)

    auto_dict = {item['id']: item for item in auto}
    human_dict = {item['id']: item for item in human}

    merged = []
    for id_, auto_item in auto_dict.items():
        if id_ in human_dict:
            merged.append({
                'id': id_,
                'user_question': auto_item['user_question'],
                'auto_reply': auto_item['auto_reply'],
                'human_reference': human_dict[id_]['human_reference'],
                'annotator_notes': human_dict[id_]['annotator_notes']
            })
    return merged


def score_accuracy(notes, auto_reply, human_ref):
    """基于标注笔记的准确性评分 (Mock)"""
    base = 0.5
    positive = ['正确', '准确', '没问题', '可以', '合理', '基本正确', '准确']
    negative = ['错误', '不对', '不准确', '不正确']
    score = base
    for p in positive:
        if p in notes:
            score += 0.1
    for n in negative:
        if n in notes:
            score -= 0.1
    if '正确' in notes or '准确' in notes:
        score += 0.05
    return max(0.0, min(1.0, score))


def score_usefulness(notes, auto_reply):
    """基于主动帮助词汇和标注的有用性评分 (Mock)"""
    base = 0.5
    positive = ['帮您', '为您', '查询', '提供', '联系', '直接', '主动', '解决', '我来', '我帮']
    negative = ['推给用户', '让用户自己', '没有帮', '自己去', '自己查看', '自己确认']
    score = base
    for p in positive:
        if p in auto_reply:
            score += 0.05
            break
    for n in negative:
        if n in notes:
            score -= 0.15
            break
    if '直接解决' in notes or '主动' in notes:
        score += 0.1
    return max(0.0, min(1.0, score))


def score_tone(notes, auto_reply):
    """基于礼貌用词和标注的语气评分 (Mock)"""
    base = 0.5
    polite = ['您好', '抱歉', '请', '谢谢', '感谢', '对不起', '非常抱歉', '不好意思']
    impolite = ['冷漠', '不耐烦', '生气', '态度差']
    score = base
    for w in polite:
        if w in auto_reply:
            score += 0.05
            break
    for w in impolite:
        if w in notes:
            score -= 0.15
            break
    if '道歉' in notes or '安抚' in notes:
        score += 0.05
    return max(0.0, min(1.0, score))


def evaluate_all(merged):
    results = []
    for item in merged:
        acc = score_accuracy(item['annotator_notes'], item['auto_reply'], item['human_reference'])
        use = score_usefulness(item['annotator_notes'], item['auto_reply'])
        tone = score_tone(item['annotator_notes'], item['auto_reply'])
        overall = (acc + use + tone) / 3
        results.append({
            'id': item['id'],
            'accuracy': acc,
            'usefulness': use,
            'tone': tone,
            'overall': overall,
            'notes': item['annotator_notes'],
            'auto_reply': item['auto_reply'],
            'user_question': item['user_question']
        })
    return results


def generate_report(results):
    n = len(results)
    overall_avg = sum(r['overall'] for r in results) / n
    acc_avg = sum(r['accuracy'] for r in results) / n
    use_avg = sum(r['usefulness'] for r in results) / n
    tone_avg = sum(r['tone'] for r in results) / n

    sorted_results = sorted(results, key=lambda x: x['overall'])
    worst_3 = sorted_results[:3]

    print("=" * 60)
    print("             自动回复质量评估报告")
    print("=" * 60)
    print(f"总样本数: {n}")
    print(f"整体平均得分: {overall_avg:.4f}")
    print(f"\n各指标平均分：")
    print(f"  准确性: {acc_avg:.4f}")
    print(f"  有用性: {use_avg:.4f}")
    print(f"  语气:   {tone_avg:.4f}")

    print("\n" + "-" * 60)
    print("最差 3 条 Case 分析：")
    for i, item in enumerate(worst_3, 1):
        print(f"\n【Case {i}】 ID: {item['id']} 整体得分: {item['overall']:.4f}")
        print(f"  用户问题: {item['user_question']}")
        print(f"  自动回复: {item['auto_reply']}")
        print(f"  得分详情: 准确性={item['accuracy']:.2f}, 有用性={item['usefulness']:.2f}, 语气={item['tone']:.2f}")
        print(f"  人工标注分析: {item['notes']}")
        suggestions = []
        if '错误' in item['notes'] or '不正确' in item['notes']:
            suggestions.append("准确性不足，建议核查事实")
        if '推给用户' in item['notes'] or '自己去' in item['notes']:
            suggestions.append("有用性低，应主动帮助用户解决问题")
        if '冷漠' in item['notes'] or '不耐烦' in item['notes']:
            suggestions.append("语气需更礼貌和富有同理心")
        if suggestions:
            print(f"  改进建议: {'；'.join(suggestions)}")

    # 额外生成一份详细的json结果
    with open('eval_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n" + "=" * 60)
    print("详细评分数据已保存至 eval_results.json")


def main():
    merged = load_data()
    results = evaluate_all(merged)
    generate_report(results)


if __name__ == '__main__':
    main()