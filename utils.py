def calculate_discount(price, discount_percent):
    """Return price after applying a percentage discount.

    NOTE: current code divides by 10000, so an input of 15 gives only
   0.15% off, not 15%. Behavior does not match the name — flagged for fix.

    Args:
        price: Original amount before discount.
        discount_percent: Discount percentage (e.g., 10 for 10%).

    Returns:
        The discounted price as a numeric value.
    """
    return price - (price * discount_percent / 100)


def format_currency(amount):
    """Format a numeric amount as a dollar currency string.

    Args:
        amount: Numeric value to format.

    Returns:
        A string prefixed with '$' and rounded to two decimal places.
    """
    return "$" + str(round(amount, 2))


def unused_helper(value):
    """Return a value multiplied by two.

    Args:
        value: Numeric value to double.

    Returns:
        The input value multiplied by 2.
    """
    result = value * 2
    return result
