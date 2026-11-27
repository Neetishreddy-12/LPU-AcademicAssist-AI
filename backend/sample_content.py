"""Fictional DEMONSTRATION content. None of this is an official LPU rule."""

DEMO_LABEL = "SAMPLE / DEMONSTRATION DATA - NOT AN OFFICIAL LPU DOCUMENT"

SYLLABUS = {
    "program": "B.Tech Computer Science and Engineering (AI & ML) - Demonstration Syllabus",
    "courses": [
        {
            "code": "CSE301", "name": "Machine Learning", "semester": 5, "credits": 4, "ltp": "3-0-2",
            "description": "Core techniques for learning from data, from linear models to ensembles, with scikit-learn labs.",
            "units": [
                {"title": "Foundations of Machine Learning", "hours": 9, "topics": ["Types of learning", "Bias-variance tradeoff", "Train/validation/test split", "Cross-validation", "Accuracy, precision, recall, F1 and ROC-AUC"]},
                {"title": "Supervised Learning", "hours": 12, "topics": ["Linear and logistic regression", "k-nearest neighbours", "Decision trees and random forests", "Support vector machines", "L1 and L2 regularization"]},
                {"title": "Unsupervised Learning and Dimensionality Reduction", "hours": 9, "topics": ["k-means clustering", "Hierarchical clustering", "DBSCAN", "Principal component analysis", "Anomaly detection"]},
                {"title": "Model Deployment and Ethics", "hours": 9, "topics": ["Gradient boosting and XGBoost", "Hyperparameter tuning", "ML pipelines in scikit-learn", "Explainability with SHAP and LIME", "Fairness and bias"]},
            ],
            "assessment": "Internal 50 marks (mid-term 20, assignments 15, quizzes 10, lab viva 5); end-term 50 marks.",
            "textbooks": ["Hands-On Machine Learning with Scikit-Learn, Keras and TensorFlow - A. Geron", "Pattern Recognition and Machine Learning - C. Bishop"],
        },
        {
            "code": "CSE302", "name": "Data Structures and Algorithms", "semester": 3, "credits": 4, "ltp": "3-1-0",
            "description": "Fundamental data structures and algorithm design paradigms with complexity analysis.",
            "units": [
                {"title": "Linear Data Structures", "hours": 10, "topics": ["Arrays and strings", "Singly and doubly linked lists", "Stacks and queues", "Deques and circular queues"]},
                {"title": "Trees and Graphs", "hours": 12, "topics": ["Binary search trees and AVL trees", "Heaps and priority queues", "Graph representations", "BFS, DFS and shortest paths"]},
                {"title": "Sorting, Searching and Hashing", "hours": 8, "topics": ["Merge sort, quick sort and heap sort", "Binary search", "Hash tables and collision handling"]},
                {"title": "Algorithm Design Techniques", "hours": 10, "topics": ["Big-O analysis", "Divide and conquer", "Greedy algorithms", "Dynamic programming"]},
            ],
            "assessment": "Internal 50 marks (mid-term 20, assignments 15, quizzes 10, participation 5); end-term 50 marks.",
            "textbooks": ["Introduction to Algorithms - Cormen, Leiserson, Rivest, Stein", "Data Structures and Algorithms in Python - Goodrich"],
        },
        {
            "code": "CSE303", "name": "Deep Learning", "semester": 6, "credits": 4, "ltp": "3-0-2",
            "description": "Neural network architectures and training practice using PyTorch.",
            "units": [
                {"title": "Neural Network Basics", "hours": 9, "topics": ["Perceptron and multilayer networks", "Activation functions", "Loss functions", "Backpropagation"]},
                {"title": "Convolutional Neural Networks", "hours": 10, "topics": ["Convolution and pooling", "ResNet and modern CNNs", "Transfer learning", "Object detection overview"]},
                {"title": "Sequence Models", "hours": 10, "topics": ["RNN, LSTM and GRU", "Attention mechanism", "Sequence-to-sequence models"]},
                {"title": "Generative Models and Practice", "hours": 10, "topics": ["Autoencoders", "GANs", "Dropout and batch normalization", "Training with PyTorch"]},
            ],
            "assessment": "Internal 50 marks (mid-term 20, assignments 15, quizzes 10, lab viva 5); end-term 50 marks.",
            "textbooks": ["Deep Learning - Goodfellow, Bengio, Courville", "Dive into Deep Learning - Zhang et al."],
        },
        {
            "code": "CSE304", "name": "Natural Language Processing", "semester": 6, "credits": 3, "ltp": "3-0-0",
            "description": "From classical text processing to transformers and retrieval-augmented generation.",
            "units": [
                {"title": "Text Processing", "hours": 8, "topics": ["Tokenization", "Stemming and lemmatization", "TF-IDF", "n-gram language models"]},
                {"title": "Embeddings and Sequence Labeling", "hours": 9, "topics": ["word2vec and GloVe", "Part-of-speech tagging", "Named entity recognition"]},
                {"title": "Transformers", "hours": 10, "topics": ["Self-attention", "BERT and GPT families", "Fine-tuning pretrained models"]},
                {"title": "Applications", "hours": 9, "topics": ["Question answering", "Summarization", "Machine translation", "Retrieval-augmented generation", "BLEU and ROUGE evaluation"]},
            ],
            "assessment": "Internal 50 marks (mid-term 20, assignments 15, quizzes 10, participation 5); end-term 50 marks.",
            "textbooks": ["Speech and Language Processing - Jurafsky and Martin"],
        },
        {
            "code": "MTH301", "name": "Probability and Statistics for AI", "semester": 4, "credits": 3, "ltp": "3-0-0",
            "description": "Mathematical foundations needed for machine learning and data science.",
            "units": [
                {"title": "Probability Basics", "hours": 8, "topics": ["Axioms of probability", "Conditional probability", "Bayes theorem"]},
                {"title": "Random Variables and Distributions", "hours": 10, "topics": ["Discrete and continuous variables", "Gaussian distribution", "Expectation and variance"]},
                {"title": "Statistical Inference", "hours": 10, "topics": ["Maximum likelihood estimation", "Confidence intervals", "Hypothesis testing and p-values"]},
                {"title": "Linear Algebra and Optimization Essentials", "hours": 9, "topics": ["Eigenvalues and eigenvectors", "Singular value decomposition", "Gradient descent", "Convexity"]},
            ],
            "assessment": "Internal 50 marks (mid-term 20, assignments 15, quizzes 10, participation 5); end-term 50 marks.",
            "textbooks": ["Probability and Statistics for Engineers - Walpole", "Mathematics for Machine Learning - Deisenroth"],
        },
    ],
}


def _syllabus_pages() -> list[str]:
    first = (
        "# Program Overview\n\n"
        "This demonstration syllabus lists selected courses of the B.Tech Computer Science and Engineering (AI & ML) program. "
        "Course codes, credits and contents are fictional and exist only to demonstrate the LPU AcademicAssist AI system.\n\n"
        "# Course Summary\n\n"
        + "\n\n".join(
            f"- {c['code']} {c['name']}: semester {c['semester']}, {c['credits']} credits, L-T-P {c['ltp']}."
            for c in SYLLABUS["courses"]
        )
        + "\n\n# Credit Note\n\n"
        "One theory credit equals one lecture hour per week. A practical credit equals two lab hours per week. "
        "Each course carries 100 marks: 50 internal and 50 end-term."
    )
    pages = [first]
    for c in SYLLABUS["courses"]:
        parts = [
            f"# {c['code']} - {c['name']}\n\n"
            f"Semester {c['semester']}. Credits: {c['credits']}. L-T-P structure: {c['ltp']}.\n\n{c['description']}"
        ]
        for i, u in enumerate(c["units"], 1):
            parts.append(f"# Unit {i}: {u['title']} ({u['hours']} hours)\n\nTopics: " + "; ".join(u["topics"]) + ".")
        parts.append("# Assessment and Textbooks\n\n" + c["assessment"] + "\n\nTextbooks: " + "; ".join(c["textbooks"]) + ".")
        pages.append("\n\n".join(parts))
    return pages


DOCUMENTS = [
    {
        "filename": "Attendance_Policy_DEMO.pdf",
        "title": "Attendance Policy",
        "category": "Attendance",
        "pages": [
            "# 1. Minimum Attendance Requirement\n\n"
            "1.1 A student must maintain at least 75% overall attendance in every registered course to be eligible for the end-term examination.\n\n"
            "1.2 Attendance is recorded for each scheduled lecture, tutorial and laboratory session. A student who enters the class more than 10 minutes after it begins is marked absent.\n\n"
            "1.3 For laboratory and practical components, the minimum required attendance is 80% of the scheduled sessions.\n\n"
            "# 2. Attendance Shortage and Condonation\n\n"
            "2.1 A student whose attendance in a course is between 65% and 74% may apply for condonation of shortage. The application must include documented medical or official reasons and a condonation fee of INR 500 per course.\n\n"
            "2.2 Condonation can be granted only once per semester per course and must be approved by the Head of Department.\n\n"
            "2.3 A student whose attendance is below 65% cannot be condoned. Such a student is awarded the NE (Not Eligible) grade and must repeat the course when it is next offered.",
            "# 3. Medical Leave\n\n"
            "3.1 A student who is absent due to illness must submit a medical certificate issued by a registered medical practitioner within 7 working days of returning to class.\n\n"
            "3.2 Approved medical leave is recorded separately but does not increase the attendance percentage unless the Head of Department grants condonation under Section 2.\n\n"
            "# 4. Official Duty Leave\n\n"
            "4.1 Students representing the university in sports, cultural or technical events may be marked present for up to 10% of the scheduled sessions, provided an approval letter from the Dean of Student Welfare is submitted before the event.\n\n"
            "# 5. Attendance Records and Disputes\n\n"
            "5.1 Attendance is updated on the student portal within 48 hours of each session.\n\n"
            "5.2 A student who finds a discrepancy must report it to the course coordinator within 5 working days. Claims raised after this period are not entertained.",
        ],
    },
    {
        "filename": "Examination_Guidelines_DEMO.pdf",
        "title": "Examination Guidelines",
        "category": "Examination",
        "pages": [
            "# 1. Examination Structure\n\n"
            "1.1 Each course is assessed out of 100 marks: 50 marks for Continuous Internal Evaluation (CIE) and 50 marks for the end-term examination.\n\n"
            "1.2 CIE consists of the mid-term examination (20 marks), assignments (15 marks), quizzes (10 marks) and class participation or lab viva (5 marks).\n\n"
            "1.3 To pass a course, a student must secure at least 40% aggregate marks and at least 35% in the end-term examination.\n\n"
            "# 2. Conduct inside the Examination Hall\n\n"
            "2.1 Students must reach the examination hall at least 20 minutes before the start time and carry the admit card and university ID card.\n\n"
            "2.2 A student arriving more than 30 minutes after the start of the examination is not allowed to enter. No student may leave the hall during the first 45 minutes.\n\n"
            "2.3 Mobile phones, smartwatches, notes and any electronic devices are prohibited. Only non-programmable calculators are allowed, and only when the question paper states so.",
            "# 3. Unfair Means\n\n"
            "3.1 For minor violations, such as possessing unauthorised material without using it, the student receives zero marks in that examination.\n\n"
            "3.2 For major violations, such as copying from material or impersonation, the student receives zero marks in the course and faces disciplinary action.\n\n"
            "3.3 A repeated violation leads to suspension for one semester.\n\n"
            "# 4. Re-evaluation\n\n"
            "4.1 A student may apply for re-evaluation of the end-term answer script within 5 working days of the result declaration, paying INR 500 per course.\n\n"
            "4.2 The script is re-evaluated by a different examiner and the outcome of the re-evaluation is final.\n\n"
            "# 5. Make-up Examination\n\n"
            "5.1 A student who misses the mid-term due to a medical emergency may request a make-up examination within 3 working days, with supporting documents. Only one make-up examination is permitted per course in a semester.\n\n"
            "5.2 Students who fail a course can appear in the supplementary examination held within 30 days after the results are declared.",
        ],
    },
    {
        "filename": "Academic_Regulations_DEMO.pdf",
        "title": "Academic Regulations",
        "category": "Regulations",
        "pages": [
            "# 1. Program Duration and Credits\n\n"
            "1.1 The B.Tech program has 8 semesters spread over 4 years. The maximum time allowed to complete the degree is 6 years.\n\n"
            "1.2 A student must earn a minimum of 160 credits to be awarded the degree.\n\n"
            "1.3 The 160 credits are distributed as follows: 96 credits of core courses, 24 credits of program electives, 12 credits of open electives, 12 credits of humanities and management courses, and 16 credits of project work and internship.\n\n"
            "# 2. Semester Credit Load\n\n"
            "2.1 The normal credit load is between 20 and 24 credits per semester.\n\n"
            "2.2 A student whose CGPA is below 6.0 may register for at most 18 credits in a semester.",
            "# 3. Course Registration\n\n"
            "3.1 Course registration is open during the first two weeks of each semester.\n\n"
            "3.2 A student may add or drop a course within the first 10 working days of the semester. Withdrawal from a course is not permitted after the mid-term examination.\n\n"
            "# 4. Backlogs and Repeat Courses\n\n"
            "4.1 A student who receives the F grade must repeat the course in its next offering or clear it in the supplementary examination.\n\n"
            "# 5. Academic Probation\n\n"
            "5.1 A student whose CGPA falls below 5.0 at the end of a semester is placed on academic probation and must attend counselling sessions.\n\n"
            "5.2 A student on probation for two consecutive semesters has the semester credit load reduced.\n\n"
            "# 6. Leave of Absence and Grievances\n\n"
            "6.1 A student may take a leave of absence for up to 2 semesters with prior written approval of the Dean of Academics.\n\n"
            "6.2 The Academic Grievance Cell responds to a written grievance within 10 working days.\n\n"
            "# 7. Award of Degree\n\n"
            "7.1 The degree is awarded when the student has completed all 160 credits with a minimum CGPA of 5.0.",
        ],
    },
    {
        "filename": "CSE_AIML_Syllabus_DEMO.pdf",
        "title": "CSE AI & ML Syllabus",
        "category": "Syllabus",
        "pages": _syllabus_pages(),
    },
    {
        "filename": "Assignment_Submission_Guidelines_DEMO.pdf",
        "title": "Assignment Submission Guidelines",
        "category": "Guidelines",
        "pages": [
            "# 1. Submission Process\n\n"
            "1.1 Assignments must be submitted through the university LMS portal as a PDF file, or as a zip file for programming assignments.\n\n"
            "1.2 The file name must follow the format RegNo_CourseCode_AssignmentNo, for example 12345678_CSE301_A2.pdf.\n\n"
            "1.3 The deadline is 11:59 PM on the due date unless the instructor announces otherwise.\n\n"
            "# 2. Late Submission and Extensions\n\n"
            "2.1 Late submissions lose 10% of the marks for each day of delay, for up to 3 days. After 3 days the assignment receives zero marks.\n\n"
            "2.2 An extension request must reach the course instructor at least 24 hours before the deadline and include a valid reason.\n\n"
            "# 3. Plagiarism and Similarity\n\n"
            "3.1 Every submission is checked by the similarity detection tool. A similarity score up to 20% is acceptable.\n\n"
            "3.2 A score between 21% and 40% requires one resubmission with a maximum of 50% of the marks. A score above 40% is referred as an academic integrity case.",
            "# 4. Formatting Requirements\n\n"
            "4.1 Documents must use A4 paper, Times New Roman 12 pt, 1.5 line spacing and 1 inch margins.\n\n"
            "4.2 Code submissions must include a README file explaining how to run the program.\n\n"
            "# 5. Group Assignments\n\n"
            "5.1 A group may have at most 4 members. Each submission must include a contribution statement listing the work done by every member.\n\n"
            "# 6. Use of AI Tools\n\n"
            "6.1 Use of generative AI tools must be disclosed in the submission. Submitting AI-generated content as one's own work without disclosure is treated as academic misconduct.\n\n"
            "# 7. Weightage\n\n"
            "7.1 Assignments carry 15 marks of the 50 internal marks in each course.",
        ],
    },
    {
        "filename": "Grading_and_CGPA_Policy_DEMO.pdf",
        "title": "Grading and CGPA Policy",
        "category": "Grading",
        "pages": [
            "# 1. Grading Scale\n\n"
            "1.1 The university uses a 10-point absolute grading scale based on the total marks out of 100.\n\n"
            "- O (Outstanding): 90 to 100 marks, 10 grade points\n"
            "- A+ (Excellent): 80 to 89 marks, 9 grade points\n"
            "- A (Very Good): 70 to 79 marks, 8 grade points\n"
            "- B+ (Good): 60 to 69 marks, 7 grade points\n"
            "- B (Above Average): 50 to 59 marks, 6 grade points\n"
            "- C (Average): 45 to 49 marks, 5 grade points\n"
            "- D (Pass): 40 to 44 marks, 4 grade points\n"
            "- F (Fail): below 40 marks, 0 grade points\n\n"
            "# 2. Special Grades\n\n"
            "2.1 I means Incomplete and must be converted within 30 days. NE means Not Eligible due to attendance shortage. W means Withdrawn. AU means Audit course. These grades carry no grade points and are excluded from SGPA and CGPA.",
            "# 3. SGPA and CGPA Calculation\n\n"
            "3.1 SGPA is the sum of (course credits multiplied by grade points) divided by the total credits registered in that semester.\n\n"
            "3.2 CGPA is calculated in the same way across all semesters completed.\n\n"
            "3.3 Example: a student scores grade A (8 points) in a 4-credit course, B+ (7 points) in a 3-credit course and O (10 points) in a 3-credit course. SGPA = (4x8 + 3x7 + 3x10) / 10 = 83 / 10 = 8.3.\n\n"
            "# 4. Repeated Courses\n\n"
            "4.1 When a course is repeated, the latest grade replaces the earlier grade in the CGPA calculation. Both attempts remain visible on the transcript.\n\n"
            "# 5. Percentage and Classification\n\n"
            "5.1 Equivalent percentage = CGPA multiplied by 9.5.\n\n"
            "5.2 First Class with Distinction requires a CGPA of 8.0 or above. First Class requires a CGPA from 6.5 to 7.99. Second Class applies to a CGPA from 5.0 to 6.49.\n\n"
            "# 6. Dean's List\n\n"
            "6.1 A student with an SGPA of 9.0 or above and no F grade in the semester is included in the Dean's List.",
        ],
    },
]
