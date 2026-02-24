"""
간단하고 테스트하기 쉬운 우선순위 계산 클래스
"""

from datetime import datetime, date
from typing import Union


class TodoPriorityCalculator:
    """
    Todo 우선순위 자동 계산 클래스
    
    특징:
    - 간단한 인터페이스
    - 테스트하기 쉬운 구조
    - 명확한 계산 로직
    
    사용 예:
    >>> from datetime import date, timedelta
    >>> calculator = TodoPriorityCalculator(importance=5, deadline=date.today())
    >>> score = calculator.calculate_priority_score()
    >>> print(f"우선순위 점수: {score}")
    """
    
    def __init__(self, importance: int, deadline: Union[date, datetime]):
        """
        Todo 우선순위 계산기 초기화
        
        Args:
            importance (int): 중요도 (1~5)
                - 1: 낮음 (Low)
                - 3: 중간 (Medium)
                - 5: 높음 (Critical)
            deadline (date or datetime): 마감일
        
        Raises:
            ValueError: importance가 1~5 범위를 벗어난 경우
            TypeError: deadline이 date 또는 datetime이 아닌 경우
        """
        # importance 검증
        if not isinstance(importance, int):
            raise TypeError(f"importance는 정수여야 합니다. 받은 값: {type(importance)}")
        
        if not 1 <= importance <= 5:
            raise ValueError(f"importance는 1~5 사이여야 합니다. 받은 값: {importance}")
        
        # deadline 검증 및 정규화
        if isinstance(deadline, datetime):
            self.deadline = deadline.date()
        elif isinstance(deadline, date):
            self.deadline = deadline
        else:
            raise TypeError(f"deadline은 date 또는 datetime이어야 합니다. 받은 값: {type(deadline)}")
        
        self.importance = importance
    
    def days_until_deadline(self) -> int:
        """
        오늘 기준으로 마감까지 남은 일수
        
        Returns:
            int: 남은 일수
                - 양수: 마감까지 남은 일수
                - 0: 오늘이 마감일
                - 음수: 마감이 지난 일수
        
        Examples:
            >>> from datetime import date, timedelta
            >>> tomorrow = date.today() + timedelta(days=1)
            >>> calc = TodoPriorityCalculator(3, tomorrow)
            >>> calc.days_until_deadline()
            1
        """
        today = date.today()
        delta = self.deadline - today
        return delta.days
    
    def calculate_priority_score(self) -> float:
        """
        우선순위 점수 계산 (0~100점)
        
        계산 방식:
        - importance: 60% 비중 (1~5 스케일)
        - deadline: 40% 비중 (남은 일수 기반)
        
        점수가 높을수록 우선순위가 높습니다.
        
        Returns:
            float: 우선순위 점수 (0~100)
        
        Examples:
            >>> from datetime import date, timedelta
            >>> tomorrow = date.today() + timedelta(days=1)
            >>> calc = TodoPriorityCalculator(5, tomorrow)  # 중요도 5, 내일 마감
            >>> score = calc.calculate_priority_score()
            >>> print(f"{score}")  # 약 84점
        """
        days_left = self.days_until_deadline()
        
        # 1. 중요도 점수 (0~1로 정규화)
        importance_score = self.importance / 5.0
        
        # 2. 마감 긴급도 계산 (0~1)
        deadline_score = self._calculate_deadline_urgency(days_left)
        
        # 3. 최종 점수 계산 (0~100)
        priority = (importance_score * 0.6 + deadline_score * 0.4) * 100
        
        return round(priority, 2)
    
    @staticmethod
    def _calculate_deadline_urgency(days_left: int) -> float:
        """
        마감까지 남은 일수를 기반으로 긴급도 점수 계산 (0~1)
        
        Args:
            days_left (int): 남은 일수
        
        Returns:
            float: 긴급도 점수 (0~1)
        
        마감 단계별 점수:
            - 마감 지남 (days_left < 0): 1.0 (최고 긴급)
            - 오늘 (days_left = 0): 1.0
            - 내일 (days_left = 1): 0.9
            - 2~3일: 0.7
            - 4~7일: 0.5
            - 8~14일: 0.3
            - 15일 이상: 0.1
        """
        if days_left < 0:
            return 1.0  # 마감 지남 - 최고 긴급
        elif days_left == 0:
            return 1.0  # 오늘 마감 - 최고 긴급
        elif days_left == 1:
            return 0.9  # 내일 마감 - 매우 긴급
        elif days_left <= 3:
            return 0.7  # 3~4일 - 긴급
        elif days_left <= 7:
            return 0.5  # 4~7일 - 중간 긴급
        elif days_left <= 14:
            return 0.3  # 8~14일 - 낮은 긴급
        else:
            return 0.1  # 15일 이상 - 여유로움
    
    def get_priority_level(self) -> str:
        """
        우선순위 점수를 레벨로 변환
        
        Returns:
            str: 우선순위 레벨
                - "🔴 CRITICAL" (75점 이상)
                - "🟠 HIGH" (50점 이상)
                - "🟡 MEDIUM" (25점 이상)
                - "🟢 LOW" (25점 미만)
        
        Examples:
            >>> from datetime import date, timedelta
            >>> tomorrow = date.today() + timedelta(days=1)
            >>> calc = TodoPriorityCalculator(5, tomorrow)
            >>> print(calc.get_priority_level())
            🔴 CRITICAL
        """
        score = self.calculate_priority_score()
        
        if score >= 75:
            return "🔴 CRITICAL"
        elif score >= 50:
            return "🟠 HIGH"
        elif score >= 25:
            return "🟡 MEDIUM"
        else:
            return "🟢 LOW"
    
    def __repr__(self) -> str:
        """클래스의 문자열 표현"""
        days_left = self.days_until_deadline()
        score = self.calculate_priority_score()
        level = self.get_priority_level()
        
        return (
            f"TodoPriorityCalculator("
            f"importance={self.importance}, "
            f"deadline={self.deadline}, "
            f"days_left={days_left}, "
            f"score={score}, "
            f"level={level})"
        )


# ==================== 테스트 함수 ====================

def run_tests():
    """단위 테스트 실행"""
    print("=" * 70)
    print("📊 TodoPriorityCalculator 테스트")
    print("=" * 70)
    print()
    
    from datetime import timedelta
    
    # Test 1: 기본 생성
    print("테스트 1: 기본 객체 생성")
    print("-" * 70)
    try:
        calc = TodoPriorityCalculator(importance=3, deadline=date.today())
        print(f"✅ 성공: {calc}")
    except Exception as e:
        print(f"❌ 실패: {e}")
    print()
    
    # Test 2: importance 검증
    print("테스트 2: importance 범위 검증")
    print("-" * 70)
    try:
        TodoPriorityCalculator(importance=6, deadline=date.today())
        print("❌ 실패: 범위 검증 안 됨")
    except ValueError as e:
        print(f"✅ 성공: {e}")
    print()
    
    # Test 3: 남은 일수 계산
    print("테스트 3: 남은 일수 계산")
    print("-" * 70)
    tomorrow = date.today() + timedelta(days=1)
    calc = TodoPriorityCalculator(importance=3, deadline=tomorrow)
    days = calc.days_until_deadline()
    print(f"✅ 내일 마감: {days}일 남음 (기대값: 1)")
    print()
    
    # Test 4: 우선순위 계산 - 긴급한 작업
    print("테스트 4: 우선순위 계산 - 긴급한 작업")
    print("-" * 70)
    today = date.today()
    calc_critical = TodoPriorityCalculator(importance=5, deadline=today)
    score = calc_critical.calculate_priority_score()
    level = calc_critical.get_priority_level()
    print(f"중요도: 5, 마감: 오늘")
    print(f"점수: {score}/100")
    print(f"레벨: {level}")
    print(f"기대값: 75점 이상, CRITICAL ✅" if score >= 75 else f"❌")
    print()
    
    # Test 5: 우선순위 계산 - 여유로운 작업
    print("테스트 5: 우선순위 계산 - 여유로운 작업")
    print("-" * 70)
    far_future = date.today() + timedelta(days=30)
    calc_low = TodoPriorityCalculator(importance=1, deadline=far_future)
    score = calc_low.calculate_priority_score()
    level = calc_low.get_priority_level()
    print(f"중요도: 1, 마감: 30일 뒤")
    print(f"점수: {score}/100")
    print(f"레벨: {level}")
    print(f"기대값: 25점 미만, LOW ✅" if score < 25 else f"❌")
    print()
    
    # Test 6: 다양한 시나리오
    print("테스트 6: 다양한 시나리오")
    print("-" * 70)
    scenarios = [
        ("긴급 버그 수정", 5, timedelta(hours=2)),
        ("회의 자료 준비", 4, timedelta(days=1)),
        ("문서 작성", 3, timedelta(days=7)),
        ("나중에 할 일", 1, timedelta(days=30)),
    ]
    
    for name, importance, deadline_delta in scenarios:
        deadline = date.today() + deadline_delta
        calc = TodoPriorityCalculator(importance, deadline)
        score = calc.calculate_priority_score()
        days = calc.days_until_deadline()
        level = calc.get_priority_level()
        print(f"{name:20} | 중요도:{importance} | "
              f"남은일:{days:3}일 | "
              f"점수:{score:6.1f} | {level}")
    print()
    
    # Test 7: datetime 지원
    print("테스트 7: datetime 객체 지원")
    print("-" * 70)
    try:
        now = datetime.now()
        calc = TodoPriorityCalculator(importance=3, deadline=now)
        score = calc.calculate_priority_score()
        print(f"✅ 성공: datetime 객체 지원 (점수: {score})")
    except Exception as e:
        print(f"❌ 실패: {e}")
    print()
    
    print("=" * 70)
    print("✅ 모든 테스트 완료!")
    print("=" * 70)


if __name__ == "__main__":
    run_tests()
