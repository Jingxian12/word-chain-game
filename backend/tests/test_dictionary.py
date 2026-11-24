# Check the word frequency to decide whether the word is exist or not
from wordfreq import zipf_frequency

test_words = [
    "apple",
    "banana",
    "serendipity",
    "quixotic",
    "ephemeral",
    "elephant",
    "xyzabc",
    "elephantxyz",
]

for word in test_words:
    frequency = zipf_frequency(word, "en")
    print(
        f"Word: {word:<15} "
        f"Frequency: {frequency:<5} "
        f"Recognized: {frequency > 0}"
    )