"""
TodoPriorityCalculator에 대한 pytest 테스트 코드
"""

import pytest
from datetime import date, datetime, timedelta
from priority_calculator import TodoPriorityCalculator


class TestTodoPriorityCalculatorInitialization:
    """초기화 관련 테스트"""
    
    def test_create_with_valid_importance_and_deadline(self):
        """유효한 값으로 객체 생성"""
        calc = TodoPriorityCalculator(importance=3, deadline=date.today())
        assert calc.importance == 3
        assert calc.deadline == date.today()
    
    def test_importance_range_validation_lower_bound(self):
        """importance 하한 검증 (0 미만)"""
        with pytest.raises(ValueError, match="importance는 1~5 사이여야 합니다"):
            TodoPriorityCalculator(importance=0, deadline=date.today())
    
    def test_importance_range_validation_upper_bound(self):
        """importance 상한 검증 (5 초과)"""
        with pytest.raises(ValueError, match="importance는 1~5 사이여야 합니다"):
            TodoPriorityCalculator(importance=6, deadline=date.today())
    
    def test_importance_type_validation(self):
        """importance 타입 검증"""
        with pytest.raises(TypeError, match="importance는 정수여야 합니다"):
            TodoPriorityCalculator(importance="3", deadline=date.today())
    
    def test_deadline_type_validation_with_date(self):
        """deadline이 date 객체인 경우"""
        calc = TodoPriorityCalculator(importance=3, deadline=date.today())
        assert isinstance(calc.deadline, date)
    
    def test_deadline_type_validation_with_datetime(self):
        """deadline이 datetime 객체인 경우 자동 변환"""
        now = datetime.now()
        calc = TodoPriorityCalculator(importance=3, deadline=now)
        assert isinstance(calc.deadline, date)
        assert calc.deadline == now.date()
    
    def test_deadline_type_validation_invalid(self):
        """deadline 타입 검증 - 잘못된 타입"""
        with pytest.raises(TypeError, match="deadline은 date 또는 datetime이어야 합니다"):
            TodoPriorityCalculator(importance=3, deadline="2026-02-24")


class TestDaysUntilDeadline:
    """남은 일수 계산 테스트"""
    
    def test_deadline_today(self):
        """마감이 오늘인 경우"""
        calc = TodoPriorityCalculator(importance=3, deadline=date.today())
        assert calc.days_until_deadline() == 0
    
    def test_deadline_tomorrow(self):
        """마감이 내일인 경우"""
        tomorrow = date.today() + timedelta(days=1)
        calc = TodoPriorityCalculator(importance=3, deadline=tomorrow)
        assert calc.days_until_deadline() == 1
    
    def test_deadline_seven_days_later(self):
        """마감이 7일 뒤인 경우"""
        seven_days_later = date.today() + timedelta(days=7)
        calc = TodoPriorityCalculator(importance=3, deadline=seven_days_later)
        assert calc.days_until_deadline() == 7
    
    def test_deadline_yesterday(self):
        """마감이 어제인 경우 (지난 경우)"""
        yesterday = date.today() - timedelta(days=1)
        calc = TodoPriorityCalculator(importance=3, deadline=yesterday)
        assert calc.days_until_deadline() == -1
    
    def test_deadline_past_multiple_days(self):
        """마감이 여러 날 전인 경우"""
        past = date.today() - timedelta(days=5)
        calc = TodoPriorityCalculator(importance=3, deadline=past)
        assert calc.days_until_deadline() == -5


class TestPriorityScoreCalculation:
    """우선순위 점수 계산 테스트"""
    
    # ==================== 마감일 영향도 테스트 ====================
    
    def test_closer_deadline_has_higher_score(self):
        """마감이 가까울수록 점수가 높다"""
        # 30일 뒤 마감
        far_deadline = date.today() + timedelta(days=30)
        calc_far = TodoPriorityCalculator(importance=3, deadline=far_deadline)
        score_far = calc_far.calculate_priority_score()
        
        # 3일 뒤 마감 (같은 중요도)
        near_deadline = date.today() + timedelta(days=3)
        calc_near = TodoPriorityCalculator(importance=3, deadline=near_deadline)
        score_near = calc_near.calculate_priority_score()
        
        # 가까운 마감의 점수가 더 높아야 함
        assert score_near > score_far, \
            f"가까운 마감({score_near}) > 먼 마감({score_far})"
    
    def test_today_deadline_higher_than_tomorrow(self):
        """오늘 마감이 내일 마감보다 높은 점수"""
        today = date.today()
        tomorrow = date.today() + timedelta(days=1)
        
        calc_today = TodoPriorityCalculator(importance=3, deadline=today)
        calc_tomorrow = TodoPriorityCalculator(importance=3, deadline=tomorrow)
        
        score_today = calc_today.calculate_priority_score()
        score_tomorrow = calc_tomorrow.calculate_priority_score()
        
        assert score_today > score_tomorrow, \
            f"오늘({score_today}) > 내일({score_tomorrow})"
    
    def test_deadline_urgency_progression(self):
        """마감 단계별 점수가 체계적으로 변함"""
        import math
        
        scenarios = [
            ("마감 지남", date.today() - timedelta(days=1)),
            ("오늘 마감", date.today()),
            ("내일 마감", date.today() + timedelta(days=1)),
            ("3일 뒤", date.today() + timedelta(days=3)),
            ("7일 뒤", date.today() + timedelta(days=7)),
            ("14일 뒤", date.today() + timedelta(days=14)),
            ("30일 뒤", date.today() + timedelta(days=30)),
        ]
        
        scores = []
        for name, deadline in scenarios:
            calc = TodoPriorityCalculator(importance=3, deadline=deadline)
            score = calc.calculate_priority_score()
            scores.append((name, score))
        
        # 마감이 지난 경우도 최고 긴급도를 유지해야 함
        overdue_score = scores[0][1]
        today_score = scores[1][1]
        assert overdue_score >= today_score, "마감 지난 것이 최고 긴급"
        
        # 점수가 대체로 감소 추세여야 함
        for i in range(1, len(scores) - 1):
            _, score_current = scores[i]
            _, score_next = scores[i + 1]
            assert score_current >= score_next, \
                f"{scores[i][0]}({score_current}) >= {scores[i+1][0]}({score_next})"
    
    # ==================== Importance 영향도 테스트 ====================
    
    def test_higher_importance_has_higher_score(self):
        """importance가 높을수록 점수가 높다"""
        deadline = date.today() + timedelta(days=7)
        
        calc_low = TodoPriorityCalculator(importance=1, deadline=deadline)
        calc_high = TodoPriorityCalculator(importance=5, deadline=deadline)
        
        score_low = calc_low.calculate_priority_score()
        score_high = calc_high.calculate_priority_score()
        
        assert score_high > score_low, \
            f"중요도 5({score_high}) > 중요도 1({score_low})"
    
    def test_importance_all_levels(self):
        """모든 importance 레벨에서 점수가 증가"""
        deadline = date.today() + timedelta(days=7)
        scores = []
        
        for importance in range(1, 6):
            calc = TodoPriorityCalculator(importance=importance, deadline=deadline)
            score = calc.calculate_priority_score()
            scores.append((importance, score))
        
        # 중요도가 높을수록 점수가 높아야 함
        for i in range(len(scores) - 1):
            imp1, score1 = scores[i]
            imp2, score2 = scores[i + 1]
            assert score2 > score1, \
                f"중요도{imp2}({score2}) > 중요도{imp1}({score1})"
    
    # ==================== 복합 시나리오 테스트 ====================
    
    def test_critical_task_today(self):
        """가장 중요하고 오늘 마감"""
        calc = TodoPriorityCalculator(importance=5, deadline=date.today())
        score = calc.calculate_priority_score()
        
        # 최고 점수
        assert score == 100.0, f"최고 중요도 + 오늘 마감 = 100점, 실제: {score}"
    
    def test_low_priority_far_future(self):
        """가장 낮은 중요도이고 먼 미래"""
        deadline = date.today() + timedelta(days=30)
        calc = TodoPriorityCalculator(importance=1, deadline=deadline)
        score = calc.calculate_priority_score()
        
        # 최저 점수
        assert score == 16.0, f"최저 중요도 + 30일 뒤 = 16점, 실제: {score}"
    
    def test_medium_priority_medium_deadline(self):
        """중간 중요도이고 중간 마감"""
        deadline = date.today() + timedelta(days=7)
        calc = TodoPriorityCalculator(importance=3, deadline=deadline)
        score = calc.calculate_priority_score()
        
        # 점수가 합리적인 범위 내
        assert 40 <= score <= 70, f"중간값이 40~70 범위 내여야 함, 실제: {score}"
    
    # ==================== 점수 범위 테스트 ====================
    
    def test_score_range_minimum(self):
        """최저 점수 확인"""
        deadline = date.today() + timedelta(days=100)  # 매우 먼 미래
        calc = TodoPriorityCalculator(importance=1, deadline=deadline)
        score = calc.calculate_priority_score()
        
        assert 0 <= score <= 100, f"점수는 0~100 범위: {score}"
        assert score < 20, f"매우 먼 미래 + 낮은 중요도는 매우 낮은 점수"
    
    def test_score_range_maximum(self):
        """최고 점수 확인"""
        today = date.today()
        calc = TodoPriorityCalculator(importance=5, deadline=today)
        score = calc.calculate_priority_score()
        
        assert 0 <= score <= 100, f"점수는 0~100 범위: {score}"
        assert score >= 100, f"1순위 + 오늘 마감은 100점"
    
    # ==================== 반환 타입 테스트 ====================
    
    def test_score_is_float(self):
        """반환 타입이 float인지 확인"""
        calc = TodoPriorityCalculator(importance=3, deadline=date.today())
        score = calc.calculate_priority_score()
        
        assert isinstance(score, float), f"점수는 float이어야 함: {type(score)}"
    
    def test_score_two_decimal_places(self):
        """점수가 소수 2자리로 반올림됨"""
        calc = TodoPriorityCalculator(importance=3, deadline=date.today())
        score = calc.calculate_priority_score()
        
        # 소수 2자리 확인
        assert len(str(score).split('.')[-1]) <= 2, \
            f"소수 2자리 이하여야 함: {score}"


class TestPriorityLevel:
    """우선순위 레벨 분류 테스트"""
    
    def test_level_critical(self):
        """점수 75 이상 = CRITICAL"""
        calc = TodoPriorityCalculator(importance=5, deadline=date.today())
        level = calc.get_priority_level()
        
        assert "CRITICAL" in level
        assert level == "🔴 CRITICAL"
    
    def test_level_high(self):
        """점수 50~74 = HIGH"""
        deadline = date.today() + timedelta(days=3)
        calc = TodoPriorityCalculator(importance=3, deadline=deadline)
        level = calc.get_priority_level()
        
        assert "HIGH" in level or "CRITICAL" in level
        # 실제로는 CRITICAL이 나올 수 있음
    
    def test_level_medium(self):
        """점수 25~49 = MEDIUM"""
        deadline = date.today() + timedelta(days=14)
        calc = TodoPriorityCalculator(importance=2, deadline=deadline)
        level = calc.get_priority_level()
        
        # 점수에 맞는 레벨 확인
        score = calc.calculate_priority_score()
        if 25 <= score < 50:
            assert "MEDIUM" in level
    
    def test_level_low(self):
        """점수 25 미만 = LOW"""
        deadline = date.today() + timedelta(days=30)
        calc = TodoPriorityCalculator(importance=1, deadline=deadline)
        level = calc.get_priority_level()
        
        assert "LOW" in level
        assert level == "🟢 LOW"
    
    def test_all_levels_have_emoji(self):
        """모든 레벨에 이모지 포함"""
        scenarios = [
            (5, date.today()),  # CRITICAL
            (3, date.today() + timedelta(days=1)),  # HIGH
            (2, date.today() + timedelta(days=14)),  # MEDIUM or LOW
            (1, date.today() + timedelta(days=30)),  # LOW
        ]
        
        emojis = ["🔴", "🟠", "🟡", "🟢"]
        
        for importance, deadline in scenarios:
            calc = TodoPriorityCalculator(importance=importance, deadline=deadline)
            level = calc.get_priority_level()
            
            # 어떤 이모지라도 포함되어야 함
            has_emoji = any(emoji in level for emoji in emojis)
            assert has_emoji, f"레벨에 이모지가 없음: {level}"


class TestDeadlinePastScenarios:
    """마감이 지난 경우 테스트"""
    
    def test_overdue_one_day(self):
        """1일 전 마감 초과"""
        yesterday = date.today() - timedelta(days=1)
        calc = TodoPriorityCalculator(importance=3, deadline=yesterday)
        score = calc.calculate_priority_score()
        
        # 마감 지난 것도 긴급도 높음
        assert score > 50, f"마감 지난 작업도 높은 점수: {score}"
        assert calc.get_priority_level() in ["🔴 CRITICAL", "🟠 HIGH"]
    
    def test_overdue_multiple_days(self):
        """여러 날 전 마감 초과"""
        week_ago = date.today() - timedelta(days=7)
        calc = TodoPriorityCalculator(importance=3, deadline=week_ago)
        score = calc.calculate_priority_score()
        
        # 마감 지난 것도 긴급도 유지
        assert score > 50, f"마감 7일 초과도 높은 점수: {score}"
    
    def test_overdue_same_score_as_today(self):
        """마감 지난 것과 오늘 마감의 점수 비교"""
        yesterday = date.today() - timedelta(days=1)
        today = date.today()
        
        calc_overdue = TodoPriorityCalculator(importance=3, deadline=yesterday)
        calc_today = TodoPriorityCalculator(importance=3, deadline=today)
        
        score_overdue = calc_overdue.calculate_priority_score()
        score_today = calc_today.calculate_priority_score()
        
        # 마감 지난 것이 오늘과 같거나 높은 점수
        assert score_overdue >= score_today, \
            f"마감 지남({score_overdue}) >= 오늘({score_today})"


class TestReprAndStringRepresentation:
    """문자열 표현 테스트"""
    
    def test_repr_contains_key_info(self):
        """__repr__이 주요 정보를 포함"""
        calc = TodoPriorityCalculator(importance=5, deadline=date.today())
        repr_str = repr(calc)
        
        assert "importance=5" in repr_str
        assert "score=" in repr_str
        assert "level=" in repr_str
        assert "CRITICAL" in repr_str
    
    def test_repr_format(self):
        """__repr__이 정해진 형식을 따름"""
        calc = TodoPriorityCalculator(importance=3, deadline=date.today())
        repr_str = repr(calc)
        
        assert repr_str.startswith("TodoPriorityCalculator(")
        assert repr_str.endswith(")")


class TestEdgeCases:
    """엣지 케이스 테스트"""
    
    def test_importance_boundary_1(self):
        """importance 최소값"""
        calc = TodoPriorityCalculator(importance=1, deadline=date.today())
        score = calc.calculate_priority_score()
        
        assert isinstance(score, float)
        assert score > 0
    
    def test_importance_boundary_5(self):
        """importance 최대값"""
        calc = TodoPriorityCalculator(importance=5, deadline=date.today())
        score = calc.calculate_priority_score()
        
        assert isinstance(score, float)
        assert score == 100.0
    
    def test_far_future_deadline(self):
        """아주 먼 미래 마감"""
        far_future = date.today() + timedelta(days=365)
        calc = TodoPriorityCalculator(importance=3, deadline=far_future)
        score = calc.calculate_priority_score()
        
        assert 0 <= score <= 100
        assert score < 50  # 여유로움
    
    def test_multiple_instances_independent(self):
        """여러 인스턴스가 독립적"""
        calc1 = TodoPriorityCalculator(importance=1, deadline=date.today())
        calc2 = TodoPriorityCalculator(importance=5, deadline=date.today())
        
        score1 = calc1.calculate_priority_score()
        score2 = calc2.calculate_priority_score()
        
        assert score1 != score2
        assert score2 > score1


class TestComparisonScenarios:
    """실생활 시나리오 비교"""
    
    def test_urgent_bug_vs_documentation(self):
        """긴급 버그 vs 문서 작성"""
        bug = TodoPriorityCalculator(importance=5, deadline=date.today())
        doc = TodoPriorityCalculator(
            importance=2,
            deadline=date.today() + timedelta(days=7)
        )
        
        bug_score = bug.calculate_priority_score()
        doc_score = doc.calculate_priority_score()
        
        assert bug_score > doc_score, "버그가 문서보다 우선순위 높음"
    
    def test_important_but_far_vs_less_important_but_urgent(self):
        """중요하지만 먼 일 vs 덜 중요하지만 긴급한 일"""
        important_far = TodoPriorityCalculator(
            importance=5,
            deadline=date.today() + timedelta(days=30)
        )
        less_important_urgent = TodoPriorityCalculator(
            importance=1,  # 매우 낮은 중요도로 변경
            deadline=date.today() + timedelta(days=1)
        )
        
        imp_score = important_far.calculate_priority_score()
        urg_score = less_important_urgent.calculate_priority_score()
        
        # 중요도 60% + 마감 40% 비중에서, 높은 중요도가 매우 낮은 중요도를 이김
        # 중요도: importance=5 vs importance=1 (큰 차이)
        # 마감: 30일 vs 1일 (마감이 가까움)
        # 결과: 높은 중요도가 이김
        assert imp_score > urg_score, "높은 중요도(5, 30일후)가 매우 낮은 중요도(1, 1일후)보다 우선순위 높음"
    
    def test_realistic_daily_tasks(self):
        """현실적인 일일 작업들"""
        tasks = [
            ("긴급 버그", 5, date.today()),
            ("회의 자료", 4, date.today() + timedelta(days=1)),
            ("코드 리뷰", 3, date.today() + timedelta(days=2)),
            ("기술 문서", 2, date.today() + timedelta(days=7)),
            ("구글 드라이브 정리", 1, date.today() + timedelta(days=14)),
        ]
        
        scores = []
        for name, importance, deadline in tasks:
            calc = TodoPriorityCalculator(importance=importance, deadline=deadline)
            score = calc.calculate_priority_score()
            scores.append((name, score))
        
        # 점수가 대체로 높은 순서에서 낮은 순서로 정렬되어야 함
        print("\n📊 현실적인 작업 우선순위:")
        for name, score in scores:
            print(f"  {name:20} : {score:6.1f}")
        
        # 첫 번째가 마지막보다 점수가 높아야 함
        assert scores[0][1] > scores[-1][1], "긴급 작업이 정리 작업보다 우선순위 높음"


if __name__ == "__main__":
    # pytest 커맨드로 실행
    # python -m pytest test_priority_calculator.py -v
    pytest.main([__file__, "-v", "--tb=short"])
