#!/bin/bash
echo "Testing Doc 41: Mayura Maru"
python /app/analyze_judgment.py 41 "Mayura Maru vs State Of Maharashtra" > /tmp/out_41.txt
echo "Testing Doc 38: Kamala Devi"
python /app/analyze_judgment.py 38 "Dr Thongram Kamala Devi vs The Dhanamanjuri University" > /tmp/out_38.txt
echo "Testing Doc 43: Bachan Singh"
python /app/analyze_judgment.py 43 "Bachan Singh vs State Of Punjab" > /tmp/out_43.txt
echo "Testing Doc 42: Ved Parkash"
python /app/analyze_judgment.py 42 "Ved Parkash Kharbanda vs Vimal Bindal" > /tmp/out_42.txt
cat /tmp/out_41.txt
echo "======================================"
cat /tmp/out_38.txt
echo "======================================"
cat /tmp/out_43.txt
echo "======================================"
cat /tmp/out_42.txt
