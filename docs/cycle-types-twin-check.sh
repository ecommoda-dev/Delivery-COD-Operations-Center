#!/usr/bin/env bash
# 🔴 فحص توأمة كتلة «نوع الدورة» (readCycleTypes + استعلامات الدفتر + latestReturn) بين الـ Workers التلاتة:
#    Ready-Orders · Shipped-Orders · In-Return-Orders (درس R1 — نسخة تتعدّل في مكان وتتنسى في التاني).
#    ⛔ بيقارن ويقول الفرق بس — **مابينسخش ولا بيعدّل**. أي تعديل على الكتلة يتعمل في الريبوهات التلاتة في نفس التمريرة.
# الاستخدام:  bash docs/cycle-types-twin-check.sh [مجلد فيه الريبوهات — الافتراضي: المجلد الأب]
ROOT="${1:-$(cd "$(dirname "$0")/../.." && pwd)}"
START='// ─── §QUEUE::latestReturn'
END='// ─── §QUEUE::shapeOrder'
extract() { awk -v s="$START" -v e="$END" 'index($0,s){on=1} index($0,e){on=0} on' "$1"; }
ref=""; fail=0; seen=0
for repo in Shipped-Orders Ready-Orders In-Return-Orders; do
  f="$ROOT/$repo/index.js"
  if [ ! -f "$f" ]; then echo "⏭️  $repo — مش موجود جنب الهب (اتخطّى)"; continue; fi
  blk="$(extract "$f")"
  if [ -z "$blk" ]; then echo "❌ $repo — الكتلة مش موجودة (المرساتين اتغيّروا؟)"; fail=1; continue; fi
  seen=$((seen+1))
  if [ -z "$ref" ]; then ref="$blk"; refname="$repo"; echo "✅ $repo — المرجع ($(echo "$blk" | wc -l) سطر)"
  elif [ "$blk" == "$ref" ]; then echo "✅ $repo — مطابق لـ $refname بالحرف"
  else echo "❌ $repo — مختلف عن $refname:"; diff <(echo "$ref") <(echo "$blk") | head -20; fail=1; fi
done
[ "$seen" -lt 2 ] && { echo "⚠️ أقل من ريبوهين متاحين — مفيش مقارنة"; exit 2; }
exit $fail
