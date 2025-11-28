from datetime import datetime, timedelta

class AdaptiveEngine:
    def __init__(self, db_session):
        self.db_session = db_session

    def get_next_review_time(self, performance_history):
        """
        Simple Spaced Repetition logic (Leitner system inspired).
        Returns the next time this item should be reviewed.
        """
        if not performance_history:
            return datetime.utcnow()
        
        # Count consecutive correct answers
        streak = 0
        for perf in reversed(performance_history):
            if perf.is_correct:
                streak += 1
            else:
                break
        
        # Intervals in days: 1, 3, 7, 14, 30...
        intervals = [0, 1, 3, 7, 14, 30]
        interval_index = min(streak, len(intervals) - 1)
        days_to_add = intervals[interval_index]
        
        last_review = performance_history[-1].timestamp
        return last_review + timedelta(days=days_to_add)

    def adjust_difficulty(self, user_id):
        """
        Returns a difficulty multiplier based on overall user accuracy.
        """
        # This could be used to filter harder questions in the generator
        # For now, just a placeholder for future expansion
        return 1.0
