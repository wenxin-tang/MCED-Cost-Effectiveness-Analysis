# Author: Claire Kim
# AI assistance: Code organization and output formatting.

# Cohort settings
# We follow 100,000 people from age 50 to age 100.
# Each step in the model is one year.
cohort_size = 100000
start_age = 50
max_age = 100
cycle_length = 1

# Screening ages
# MCED screening stops at age 79.
# Usual care screening is counted to age 85.
MCED_end_age = 79
UC_end_age = 85

# MCED test
# Each MCED test costs $949.
# 90% of people take the test when offered.
MCED_test_cost = 949
MCED_adherence = 0.90

# MCED test performance
# Specificity is 0.995, so 0.5% of people without cancer
# get a false positive.
# CSO accuracy is 0.887, so 88.7% of true positives get
# the right cancer signal origin.
MCED_specificity = 0.995
CSO_accuracy = 0.887

# Costs and health
# Both costs and health are discounted at 3% per year.
# Treatment costs are counted for 5 years after diagnosis.
cost_discount_rate = 0.03
health_discount_rate = 0.03
treatment_duration = 5

# False positives
# A false positive lowers quality of life by 0.05
# for 0.5 years. Check the source for these numbers
# before the final submission.
FP_disutility = 0.05
FP_disutility_duration = 0.5

# Overdiagnosis
# 5% of people who die without a cancer diagnosis are
# assumed to have had an undiagnosed cancer.
undiagnosed_cancer_at_death = 0.05

# Cancer stages
stages = [1, 2, 3, 4]
