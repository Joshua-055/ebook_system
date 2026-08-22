import pandas as pd
from tabulate import tabulate

# ==================================================
# 1. READ DATASETS
# ==================================================

dataset_a = pd.read_excel("BTIS3043_Dataset_A_Existing_eBook_Collection.xlsx")

dataset_b = pd.read_excel("BTIS3043_Dataset_B_Academic_eBook_Catalogue.xlsx")

dataset_c = pd.read_excel("BTIS3043_Dataset_C_eBook_Acquisition_Catalogue.xlsx")


# ==================================================
# 2. KEEP ONLY TEACHER-FILTERED ATTRIBUTES
# ==================================================

dataset_a = dataset_a[
    [
        "No.",
        "eBook ISBN",
        "Title",
        "Edition",
        "Copyright Year",
        "Author",
        "Quantity",
        "Recommended by",
        "Unit Net Price",
        "6% Digital Service Tax",
        "Line Total",
    ]
]

dataset_b = dataset_b[
    [
        "Discipline (Level 1)",
        "Discipline (Level 2)",
        "Discipline (Level 3)",
        "Discipline (Level 4)",
        "eBook ISBN",
        "Print ISBN ",
        "Author",
        "Title",
        "Ed",
        "Copyright",
    ]
]

dataset_c = dataset_c[
    [
        "S/N",
        "Category",
        "Discipline",
        "eBook Format",
        "VBID",
        "eISBN",
        "Print  ISBN",
        "Author",
        "Title",
        "Edition",
        "Copyright Year",
    ]
]


# ==================================================
# 3. SHARED FUZZY MEMBERSHIP FUNCTIONS
# ==================================================


# Publication Recency
def publication_recency(year):

    try:
        year = int(year)

    except:
        return 0.0

    if year >= 2020:
        return 1.0

    elif year >= 2015:
        return 0.7

    elif year >= 2010:
        return 0.4

    else:
        return 0.1


# Affordability for Dataset A
def affordability(price):

    try:
        price = float(price)

    except:
        return 0.0

    if price <= 200:
        return 1.0

    elif price <= 500:
        return 0.7

    else:
        return 0.4


# Format Suitability for Dataset C
def format_suitability(format_type):

    format_type = str(format_type).lower()

    if format_type in ["pdf", "epub"]:
        return 1.0

    return 0.7


# ==================================================
# 4. SCENARIO 1 KEYWORDS
# Artificial Intelligence, Programming and
# Mathematical Foundations
# ==================================================

AI_KEYWORDS = [
    "artificial intelligence",
    "intelligent systems",
    "machine learning",
    "computer vision",
    "robotics",
    "expert systems",
    "knowledge representation",
]

PROGRAMMING_KEYWORDS = [
    "python",
    "java",
    "c++",
    "c programming",
    "algorithms",
    "data structures",
]

MATH_KEYWORDS = [
    "statistics",
    "probability",
    "linear algebra",
    "discrete mathematics",
    "calculus",
    "optimization",
    "decision analysis",
]


# ==================================================
# 5. SCENARIO 1 BASIC PREDICATES
# ==================================================


def ai_related_s1(text):

    text = str(text).lower()

    return any(keyword in text for keyword in AI_KEYWORDS)


def programming_support_s1(text):

    text = str(text).lower()

    return any(keyword in text for keyword in PROGRAMMING_KEYWORDS)


def mathematical_support_s1(text):

    text = str(text).lower()

    return any(keyword in text for keyword in MATH_KEYWORDS)


# ==================================================
# 6. SCENARIO 1 COMBINED PREDICATE
# ==================================================


def get_relationship_s1(text):

    if ai_related_s1(text):
        return "AI Related"

    elif programming_support_s1(text):
        return "Programming Support"

    elif mathematical_support_s1(text):
        return "Mathematical Support"

    return None


# ==================================================
# 7. SCENARIO 1 TOPIC RELEVANCE
# ==================================================


def topic_relevance_s1(relationship):

    if relationship == "AI Related":
        return 1.0

    elif relationship == "Programming Support":
        return 0.8

    elif relationship == "Mathematical Support":
        return 0.8

    return 0.0


# ==================================================
# 8. PROCESS SCENARIO 1 DATASET A
# ==================================================


def process_dataset_a_s1():

    results = dataset_a.copy()

    print("=" * 80)
    print("SCENARIO 1: ARTIFICIAL INTELLIGENCE, PROGRAMMING AND")
    print("MATHEMATICAL FOUNDATIONS")
    print("DATASET A")
    print("=" * 80)

    results["Relationship"] = results["Title"].apply(get_relationship_s1)

    predicate_results = results[results["Relationship"].notna()].copy()

    print("\nPREDICATE RESULTS")
    print("-" * 80)
    print(f"Number of matching records: " f"{len(predicate_results)}")

    if predicate_results.empty:

        print("No records satisfied the predefined " "Scenario 1 predicate conditions.")

        return predicate_results

    predicate_results["Rank"] = range(1, len(predicate_results) + 1)

    print(
        tabulate(
            predicate_results[["Rank", "Title", "Relationship"]].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None],
        )
    )

    fuzzy_results = predicate_results.copy()

    fuzzy_results["Topic Relevance"] = fuzzy_results["Relationship"].apply(
        topic_relevance_s1
    )

    fuzzy_results["Publication Recency"] = fuzzy_results["Copyright Year"].apply(
        publication_recency
    )

    fuzzy_results["Affordability"] = fuzzy_results["Unit Net Price"].apply(
        affordability
    )

    fuzzy_results["Final Suitability Score"] = (
        fuzzy_results["Topic Relevance"]
        + fuzzy_results["Publication Recency"]
        + fuzzy_results["Affordability"]
    ) / 3

    fuzzy_results = fuzzy_results.sort_values(
        "Final Suitability Score", ascending=False
    ).reset_index(drop=True)

    fuzzy_results["Rank"] = range(1, len(fuzzy_results) + 1)

    print("\nFUZZY ENHANCED RESULTS")
    print("-" * 80)

    print(
        tabulate(
            fuzzy_results[
                [
                    "Rank",
                    "Title",
                    "Relationship",
                    "Topic Relevance",
                    "Publication Recency",
                    "Affordability",
                    "Final Suitability Score",
                ]
            ].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None, None, None, None, None],
        )
    )

    return fuzzy_results


# ==================================================
# 9. PROCESS SCENARIO 1 DATASET B
# ==================================================


def process_dataset_b_s1():

    results = dataset_b.copy()

    print("\n" + "=" * 80)
    print("SCENARIO 1: ARTIFICIAL INTELLIGENCE, PROGRAMMING AND")
    print("MATHEMATICAL FOUNDATIONS")
    print("DATASET B")
    print("=" * 80)

    topic_columns = [
        "Title",
        "Discipline (Level 1)",
        "Discipline (Level 2)",
        "Discipline (Level 3)",
        "Discipline (Level 4)",
    ]

    results["Search Text"] = (
        results[topic_columns].fillna("").astype(str).agg(" ".join, axis=1)
    )

    results["Relationship"] = results["Search Text"].apply(get_relationship_s1)

    predicate_results = results[results["Relationship"].notna()].copy()

    print("\nPREDICATE RESULTS")
    print("-" * 80)
    print(f"Number of matching records: " f"{len(predicate_results)}")

    if predicate_results.empty:

        print("No records satisfied the predefined " "Scenario 1 predicate conditions.")

        return predicate_results

    predicate_results["Rank"] = range(1, len(predicate_results) + 1)

    print(
        tabulate(
            predicate_results[["Rank", "Title", "Relationship"]].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None],
        )
    )

    fuzzy_results = predicate_results.copy()

    fuzzy_results["Topic Relevance"] = fuzzy_results["Relationship"].apply(
        topic_relevance_s1
    )

    fuzzy_results["Publication Recency"] = fuzzy_results["Copyright"].apply(
        publication_recency
    )

    fuzzy_results["Final Suitability Score"] = (
        fuzzy_results["Topic Relevance"] + fuzzy_results["Publication Recency"]
    ) / 2

    fuzzy_results = fuzzy_results.sort_values(
        "Final Suitability Score", ascending=False
    ).reset_index(drop=True)

    fuzzy_results["Rank"] = range(1, len(fuzzy_results) + 1)

    print("\nFUZZY ENHANCED RESULTS")
    print("-" * 80)

    print(
        tabulate(
            fuzzy_results[
                [
                    "Rank",
                    "Title",
                    "Relationship",
                    "Topic Relevance",
                    "Publication Recency",
                    "Final Suitability Score",
                ]
            ].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None, None, None, None],
        )
    )

    return fuzzy_results


# ==================================================
# 10. PROCESS SCENARIO 1 DATASET C
# ==================================================


def process_dataset_c_s1():

    results = dataset_c.copy()

    print("\n" + "=" * 80)
    print("SCENARIO 1: ARTIFICIAL INTELLIGENCE, PROGRAMMING AND")
    print("MATHEMATICAL FOUNDATIONS")
    print("DATASET C")
    print("=" * 80)

    topic_columns = ["Title", "Category", "Discipline"]

    results["Search Text"] = (
        results[topic_columns].fillna("").astype(str).agg(" ".join, axis=1)
    )

    results["Relationship"] = results["Search Text"].apply(get_relationship_s1)

    predicate_results = results[results["Relationship"].notna()].copy()

    print("\nPREDICATE RESULTS")
    print("-" * 80)
    print(f"Number of matching records: " f"{len(predicate_results)}")

    if predicate_results.empty:

        print("No records satisfied the predefined " "Scenario 1 predicate conditions.")

        return predicate_results

    predicate_results["Rank"] = range(1, len(predicate_results) + 1)

    print(
        tabulate(
            predicate_results[["Rank", "Title", "Relationship"]].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None],
        )
    )

    fuzzy_results = predicate_results.copy()

    fuzzy_results["Topic Relevance"] = fuzzy_results["Relationship"].apply(
        topic_relevance_s1
    )

    fuzzy_results["Publication Recency"] = fuzzy_results["Copyright Year"].apply(
        publication_recency
    )

    fuzzy_results["Format Suitability"] = fuzzy_results["eBook Format"].apply(
        format_suitability
    )

    fuzzy_results["Final Suitability Score"] = (
        fuzzy_results["Topic Relevance"]
        + fuzzy_results["Publication Recency"]
        + fuzzy_results["Format Suitability"]
    ) / 3

    fuzzy_results = fuzzy_results.sort_values(
        "Final Suitability Score", ascending=False
    ).reset_index(drop=True)

    fuzzy_results["Rank"] = range(1, len(fuzzy_results) + 1)

    print("\nFUZZY ENHANCED RESULTS")
    print("-" * 80)

    print(
        tabulate(
            fuzzy_results[
                [
                    "Rank",
                    "Title",
                    "Relationship",
                    "Topic Relevance",
                    "Publication Recency",
                    "Format Suitability",
                    "Final Suitability Score",
                ]
            ].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None, None, None, None, None],
        )
    )

    return fuzzy_results


# ==================================================
# 11. SCENARIO 2 KEYWORDS
# Cybersecurity and Secure Computing
# ==================================================

DIRECT_SECURITY_KEYWORDS = [
    "cybersecurity",
    "security in computing",
    "computer security",
    "network security",
    "cryptography",
    "digital forensics",
    "information assurance",
    "secure systems",
]

RELATED_SECURITY_KEYWORDS = ["privacy"]


# ==================================================
# 12. SCENARIO 2 BASIC PREDICATES
# ==================================================


def direct_security_s2(text):

    text = str(text).lower()

    return any(keyword in text for keyword in DIRECT_SECURITY_KEYWORDS)


def related_security_s2(text):

    text = str(text).lower()

    return any(keyword in text for keyword in RELATED_SECURITY_KEYWORDS)


# ==================================================
# 13. SCENARIO 2 COMBINED PREDICATE
# ==================================================


def get_relationship_s2(text):

    if direct_security_s2(text):
        return "Direct Security"

    elif related_security_s2(text):
        return "Related Security"

    return None


# ==================================================
# 14. SCENARIO 2 TOPIC RELEVANCE
# ==================================================


def topic_relevance_s2(relationship):

    if relationship == "Direct Security":
        return 1.0

    elif relationship == "Related Security":
        return 0.8

    return 0.0


# ==================================================
# 15. PROCESS SCENARIO 2 DATASET A
# ==================================================


def process_dataset_a_s2():

    results = dataset_a.copy()

    print("\n" + "=" * 80)
    print("SCENARIO 2: CYBERSECURITY AND SECURE COMPUTING")
    print("DATASET A")
    print("=" * 80)

    results["Relationship"] = results["Title"].apply(get_relationship_s2)

    predicate_results = results[results["Relationship"].notna()].copy()

    print("\nPREDICATE RESULTS")
    print("-" * 80)
    print(f"Number of matching records: " f"{len(predicate_results)}")

    if predicate_results.empty:

        print("No records satisfied the predefined " "Scenario 2 predicate conditions.")

        return predicate_results

    predicate_results["Rank"] = range(1, len(predicate_results) + 1)

    print(
        tabulate(
            predicate_results[["Rank", "Title", "Relationship"]].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None],
        )
    )

    fuzzy_results = predicate_results.copy()

    fuzzy_results["Topic Relevance"] = fuzzy_results["Relationship"].apply(
        topic_relevance_s2
    )

    fuzzy_results["Publication Recency"] = fuzzy_results["Copyright Year"].apply(
        publication_recency
    )

    fuzzy_results["Affordability"] = fuzzy_results["Unit Net Price"].apply(
        affordability
    )

    fuzzy_results["Final Suitability Score"] = (
        fuzzy_results["Topic Relevance"]
        + fuzzy_results["Publication Recency"]
        + fuzzy_results["Affordability"]
    ) / 3

    fuzzy_results = fuzzy_results.sort_values(
        "Final Suitability Score", ascending=False
    ).reset_index(drop=True)

    fuzzy_results["Rank"] = range(1, len(fuzzy_results) + 1)

    print("\nFUZZY ENHANCED RESULTS")
    print("-" * 80)

    print(
        tabulate(
            fuzzy_results[
                [
                    "Rank",
                    "Title",
                    "Relationship",
                    "Topic Relevance",
                    "Publication Recency",
                    "Affordability",
                    "Final Suitability Score",
                ]
            ].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None, None, None, None, None],
        )
    )

    return fuzzy_results


# ==================================================
# 16. PROCESS SCENARIO 2 DATASET B
# ==================================================


def process_dataset_b_s2():

    results = dataset_b.copy()

    print("\n" + "=" * 80)
    print("SCENARIO 2: CYBERSECURITY AND SECURE COMPUTING")
    print("DATASET B")
    print("=" * 80)

    topic_columns = [
        "Title",
        "Discipline (Level 1)",
        "Discipline (Level 2)",
        "Discipline (Level 3)",
        "Discipline (Level 4)",
    ]

    results["Search Text"] = (
        results[topic_columns].fillna("").astype(str).agg(" ".join, axis=1)
    )

    results["Relationship"] = results["Search Text"].apply(get_relationship_s2)

    predicate_results = results[results["Relationship"].notna()].copy()

    print("\nPREDICATE RESULTS")
    print("-" * 80)
    print(f"Number of matching records: " f"{len(predicate_results)}")

    if predicate_results.empty:

        print("No records satisfied the predefined " "Scenario 2 predicate conditions.")

        return predicate_results

    predicate_results["Rank"] = range(1, len(predicate_results) + 1)

    print(
        tabulate(
            predicate_results[["Rank", "Title", "Relationship"]].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None],
        )
    )

    fuzzy_results = predicate_results.copy()

    fuzzy_results["Topic Relevance"] = fuzzy_results["Relationship"].apply(
        topic_relevance_s2
    )

    fuzzy_results["Publication Recency"] = fuzzy_results["Copyright"].apply(
        publication_recency
    )

    fuzzy_results["Final Suitability Score"] = (
        fuzzy_results["Topic Relevance"] + fuzzy_results["Publication Recency"]
    ) / 2

    fuzzy_results = fuzzy_results.sort_values(
        "Final Suitability Score", ascending=False
    ).reset_index(drop=True)

    fuzzy_results["Rank"] = range(1, len(fuzzy_results) + 1)

    print("\nFUZZY ENHANCED RESULTS")
    print("-" * 80)

    print(
        tabulate(
            fuzzy_results[
                [
                    "Rank",
                    "Title",
                    "Relationship",
                    "Topic Relevance",
                    "Publication Recency",
                    "Final Suitability Score",
                ]
            ].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None, None, None, None],
        )
    )

    return fuzzy_results


# ==================================================
# 17. PROCESS SCENARIO 2 DATASET C
# ==================================================


def process_dataset_c_s2():

    results = dataset_c.copy()

    print("\n" + "=" * 80)
    print("SCENARIO 2: CYBERSECURITY AND SECURE COMPUTING")
    print("DATASET C")
    print("=" * 80)

    topic_columns = ["Title", "Category", "Discipline"]

    results["Search Text"] = (
        results[topic_columns].fillna("").astype(str).agg(" ".join, axis=1)
    )

    results["Relationship"] = results["Search Text"].apply(get_relationship_s2)

    predicate_results = results[results["Relationship"].notna()].copy()

    print("\nPREDICATE RESULTS")
    print("-" * 80)
    print(f"Number of matching records: " f"{len(predicate_results)}")

    if predicate_results.empty:

        print("No records satisfied the predefined " "Scenario 2 predicate conditions.")

        return predicate_results

    predicate_results["Rank"] = range(1, len(predicate_results) + 1)

    print(
        tabulate(
            predicate_results[["Rank", "Title", "Relationship"]].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None],
        )
    )

    fuzzy_results = predicate_results.copy()

    fuzzy_results["Topic Relevance"] = fuzzy_results["Relationship"].apply(
        topic_relevance_s2
    )

    fuzzy_results["Publication Recency"] = fuzzy_results["Copyright Year"].apply(
        publication_recency
    )

    fuzzy_results["Format Suitability"] = fuzzy_results["eBook Format"].apply(
        format_suitability
    )

    fuzzy_results["Final Suitability Score"] = (
        fuzzy_results["Topic Relevance"]
        + fuzzy_results["Publication Recency"]
        + fuzzy_results["Format Suitability"]
    ) / 3

    fuzzy_results = fuzzy_results.sort_values(
        "Final Suitability Score", ascending=False
    ).reset_index(drop=True)

    fuzzy_results["Rank"] = range(1, len(fuzzy_results) + 1)

    print("\nFUZZY ENHANCED RESULTS")
    print("-" * 80)

    print(
        tabulate(
            fuzzy_results[
                [
                    "Rank",
                    "Title",
                    "Relationship",
                    "Topic Relevance",
                    "Publication Recency",
                    "Format Suitability",
                    "Final Suitability Score",
                ]
            ].head(5),
            headers="keys",
            tablefmt="grid",
            showindex=False,
            maxcolwidths=[None, 45, None, None, None, None, None],
        )
    )

    return fuzzy_results


# ==================================================
# 18. RUN SCENARIO 1
# ==================================================

result_a_s1 = process_dataset_a_s1()

result_b_s1 = process_dataset_b_s1()

result_c_s1 = process_dataset_c_s1()


print("\n" + "=" * 80)
print("SCENARIO 1 COMPLETED")
print("=" * 80)


# ==================================================
# 19. RUN SCENARIO 2
# ==================================================

result_a_s2 = process_dataset_a_s2()

result_b_s2 = process_dataset_b_s2()

result_c_s2 = process_dataset_c_s2()


print("\n" + "=" * 80)
print("SCENARIO 2 COMPLETED")
print("=" * 80)
