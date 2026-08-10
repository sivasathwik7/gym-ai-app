with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re

# Let's look for any file section markers or anything that suggests missing implementation
# Specifically schemas missing nutritional details, missing user schema fields in actual models, etc.

# Look at what the trainer_ai.py references that might not be implemented yet
print("=== Searching for feature areas ===")

keywords = [
    'achievement', 'gamification', 'streak', 'notification',
    'progress photo', 'body fat', 'chat', 'llm', 'openai',
    'user goal', 'onboarding', 'refresh', 'forgot password',
    'upload', 'image', 'photo', 'schedule', 'plan', 'training plan',
    'rest api', 'frontend', 'dashboard', 'chart', 'graph'
]

for keyword in keywords:
    count = text.lower().count(keyword.lower())
    if count > 0:
        print(f"'{keyword}': mentioned {count} times")
