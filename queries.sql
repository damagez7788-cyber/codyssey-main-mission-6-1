-- Q01부터 순서대로 실행. Q09/Q10은 데이터가 변경되므로 학습용 DB에서만 실행.

-- Actual result Q01 ['id', 'title', 'estimated_minutes']: [[11, "작업 11", 130], [8, "작업 08", 100], [5, "작업 05", 70], [2, "작업 02", 40]]
-- Q01 [단순] 질문: 진행 중인 작업 5개를 예상 시간이 긴 순서로 찾으려면?
-- 업무 목적: 현장 배정 순서 확인
SELECT id,title,estimated_minutes FROM work_orders WHERE status='in_progress' ORDER BY estimated_minutes DESC,id LIMIT 5;

-- Actual result Q02 ['id', 'order_id', 'minutes']: [[20, 8, 100], [19, 7, 95], [18, 6, 90]]
-- Q02 [단순] 질문: 30분 이상 소요된 기록 중 긴 기록 3개는?
-- 업무 목적: 시간이 많이 든 작업 검토
SELECT id,order_id,minutes FROM work_logs WHERE minutes>=30 ORDER BY minutes DESC,id LIMIT 3;

-- Actual result Q03 ['id', 'label', 'title']: [[1, "가상 현장 01", "작업 01"], [1, "가상 현장 01", "작업 08"], [2, "가상 현장 02", "작업 02"], [2, "가상 현장 02", "작업 09"], [3, "가상 현장 03", "작업 03"], [3, "가상 현장 03", "작업 10"], [4, "가상 현장 04", "작업 04"], [4, "가상 현장 04", "작업 11"], [5, "가상 현장 05", "작업 05"], [5, "가상 현장 05", "작업 12"], [6, "가상 현장 06", "작업 06"], [7, "가상 현장 07", "작업 07"]]
-- Q03 [INNER JOIN] 질문: 작업이 있는 현장과 작업 제목을 함께 보려면?
-- 업무 목적: 실제 배정된 현장 파악
SELECT c.id,c.label,w.title FROM clients c INNER JOIN work_orders w ON w.client_id=c.id ORDER BY c.id,w.id;

-- Actual result Q04 ['label', 'title']: [["가상 담당 03", "작업 03"], ["가상 담당 06", "작업 06"], ["가상 담당 01", "작업 09"], ["가상 담당 04", "작업 12"]]
-- Q04 [INNER JOIN] 질문: 완료 작업의 담당자와 제목을 보려면?
-- 업무 목적: 완료 보고 대상 확인
SELECT t.label,w.title FROM technicians t INNER JOIN work_orders w ON w.technician_id=t.id WHERE w.status='done' ORDER BY w.id;

-- Actual result Q05 ['id', 'label', 'title']: [[1, "가상 현장 01", "작업 01"], [1, "가상 현장 01", "작업 08"], [2, "가상 현장 02", "작업 02"], [2, "가상 현장 02", "작업 09"], [3, "가상 현장 03", "작업 03"], [3, "가상 현장 03", "작업 10"], [4, "가상 현장 04", "작업 04"], [4, "가상 현장 04", "작업 11"], [5, "가상 현장 05", "작업 05"], [5, "가상 현장 05", "작업 12"], [6, "가상 현장 06", "작업 06"], [7, "가상 현장 07", "작업 07"], [8, "가상 현장 08", null], [9, "가상 현장 09", null], [10, "가상 현장 10", null]]
-- Q05 [LEFT JOIN] 질문: 아직 작업이 없는 현장까지 함께 보려면?
-- 업무 목적: 누락된 현장 확인
SELECT c.id,c.label,w.title FROM clients c LEFT JOIN work_orders w ON w.client_id=c.id ORDER BY c.id,w.id;

-- Actual result Q06 ['client_id', 'orders', 'total_minutes']: [[1, 2, 130], [2, 2, 150], [3, 2, 170], [4, 2, 190], [5, 2, 210], [6, 1, 80], [7, 1, 90]]
-- Q06 [GROUP BY] 질문: 현장별 작업 건수와 예상 시간 합은?
-- 업무 목적: 현장별 업무량 비교
SELECT client_id,COUNT(*) AS orders,SUM(estimated_minutes) AS total_minutes FROM work_orders GROUP BY client_id ORDER BY client_id;

-- Actual result Q07 ['order_id', 'total_minutes']: [[8, 140], [7, 130], [6, 120], [5, 110], [4, 100], [3, 90], [2, 80], [1, 70]]
-- Q07 [GROUP BY] 질문: 기록 시간이 60분을 넘는 작업과 시간 합은?
-- 업무 목적: 소요 시간 집중 작업 확인
SELECT order_id,SUM(minutes) AS total_minutes FROM work_logs GROUP BY order_id HAVING SUM(minutes)>60 ORDER BY total_minutes DESC,order_id;

-- Actual result Q08 ['id', 'title', 'estimated_minutes']: [[12, "작업 12", 140], [11, "작업 11", 130], [10, "작업 10", 120], [9, "작업 09", 110], [8, "작업 08", 100], [7, "작업 07", 90]]
-- Q08 [서브쿼리] 질문: 전체 평균보다 예상 시간이 긴 작업은?
-- 업무 목적: 상대적으로 큰 작업 선별
SELECT id,title,estimated_minutes FROM work_orders WHERE estimated_minutes>(SELECT AVG(estimated_minutes) FROM work_orders) ORDER BY estimated_minutes DESC,id;

-- Actual result Q09 ['id', 'title', 'status']: [[1, "작업 01", "done"]]
-- Q09 [UPDATE] 질문: 1번 작업을 완료 상태로 바꾸려면?
-- 업무 목적: 작업 상태 관리
UPDATE work_orders SET status='done' WHERE id=1 RETURNING id,title,status;

-- Actual result Q10 ['id', 'order_id', 'note']: [[20, 8, "가상 기록 20"]]
-- Q10 [DELETE] 질문: 잘못 입력한 마지막 가상 기록 20번을 지우려면?
-- 업무 목적: 기록 정정
DELETE FROM work_logs WHERE id=20 RETURNING id,order_id,note;
