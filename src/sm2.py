from datetime import datetime, timedelta
import math

def calculate_sm2(
    quality: int, 
    repetition: int, 
    easiness_factor: float, 
    interval: int
) -> tuple[datetime, int, float, int]:
    """
    Calculate the next review date and updated SM-2 parameters based on user feedback.
    
    Args:
        quality: User's feedback score.
                 5 = Perfect response (Easy)
                 3 = Correct response, but with significant difficulty (Hard)
                 1 = Incorrect response (Forgot)
        repetition: Number of consecutive correct recalls.
        easiness_factor: Current easiness factor for the item.
        interval: Current interval in days.
        
    Returns:
        tuple containing (next_review_date, new_repetition, new_easiness_factor, new_interval)
    """
    
    if quality >= 3:
        # Correctly remembered
        if repetition == 0:
            new_interval = 1
        elif repetition == 1:
            new_interval = 6
        else:
            new_interval = max(round(interval * easiness_factor), interval + 1)
        new_repetition = repetition + 1
    else:
        # Forgot entirely
        new_repetition = 0
        new_interval = 1

    # Update easiness factor
    new_easiness_factor = easiness_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    new_easiness_factor = max(1.3, new_easiness_factor)  # Minimum limit of 1.3

    # Calculate next review date
    next_review_date = datetime.now() + timedelta(days=new_interval)

    return next_review_date, new_repetition, new_easiness_factor, new_interval
