import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

document = """
📘 General Information
Q1. What degree does the Computer Science department offer?
 A: The department offers a 4-year BS (Honors) in Computer Science.
Q2. How many total credit hours are required to complete the BS CS program?
 A: A total of 132 credit hours are required.
Q3. Is this program accredited?
 A: Yes, it is accredited by the National Computing Education Accreditation Council (NCEAC) of HEC.
Q4. What is the duration of the BS CS degree?
 A: The program spans 4 years.

📋 Curriculum Structure
Q5. How are the 132 credit hours distributed?
 A:
●Core Courses: 58 credits

●Supporting Courses: 22 credits

●Computing Electives: 12 credits

●General Education: 47 credits

●University Electives: 6 credits
 (Note: 13 overlapping credits are counted once.)

Q6. What does “core course” mean?
 A: Core courses are compulsory and form the foundation of computer science knowledge.
Q7. What are supporting courses?
 A: Supporting courses come from related disciplines like Math and Statistics and are compulsory for CS students.
Q8. What are computing electives?
 A: These are optional courses students choose from advanced computing areas to build specializations.

🎯 Learning Objectives & Outcomes
Q9. What are the learning objectives of the program?
 A:
●Core computing knowledge

●Ethical professionalism

●Leadership

●Continuous learning

Q10. What are the key program learning outcomes?
 A:
●Problem-solving

●Teamwork

●Ethical understanding

●Lifelong learning

●Modern tool usage

●Effective communication


🧠 Course-Specific Information
Q11. What are some of the core courses in the program?
 A:
●COMP 102: Programming I

●COMP 111: Programming II

●COMP 200: Data Structures & Algorithms

●COMP 301: Operating Systems

●COMP 360: Artificial Intelligence

●COMP 497: Senior Project (Capstone)

Q12. How many credits is the Senior Project worth?
 A: 6 credits, spread across two semesters.
Q13. Which course teaches artificial intelligence?
 A: COMP 360: Introduction to Artificial Intelligence
Q14. What is COMP 497?
 A: It is the Senior Project course, where students work on a major project across two semesters.
Q15. Is there a course on cybersecurity?
 A: Yes, COMP 421: Information Security and CSCS 321: Cyber Security.

📈 Electives and Specialization
Q16. Can students take courses in Machine Learning or Data Science?
 A: Yes, options include:
●CSCS 460: Machine Learning

●CSCS 456: Deep Learning

●CSCS 368: Data Visualization

●CSCS 455: Data Mining & Warehousing

Q17. Are there any courses in Mobile or Game Development?
 A: Yes:
●CSCS 468: Mobile Application Development

●CSCS 470: Game Development

Q18. Can students learn Web Development?
 A: Yes, in CSCS 342: Web Application Development.

🔁 Transfer and Enrollment Policies
Q19. Can I transfer into the BS CS program?
 A: Yes, if you have:
●Required T-score

●3.0 CGPA or higher

●Relevant academic background

●Grade B in test course(s)

●Seat availability

●Chairperson's approval

Q20. Can students from other departments take CS courses?
 A: Only CSCS 100: Introduction to Computing is freely open. For others, they need chairperson approval and are admitted during add/drop if seats are available.

📚 General Education Requirements
Q21. Do core and supporting CS courses cover General Education credits?
 A: Yes, 13 credit hours from CS courses also fulfill GenEd Science/Math requirements.
Q22. What is CSCS 100?
 A: An introductory computing course for freshmen, covering basic tools and computing concepts.

🛠️ Technical Skills Courses
Q23. Which courses focus on programming skills?
 A:
●COMP 102: Programming I (Intro)

●COMP 111: Programming II (OOP)

●CSCS 290: Java Programming

●CSCS 291: C/C++ Programming

Q24. Is there a course on Data Structures and Algorithms?
 A: Yes, COMP 200.
Q25. Are there courses on Hardware and Architecture?
 A: Yes:
●COMP 206: Digital Logic Design

●COMP 300: Assembly & Organization

●COMP 452: Computer Architecture


🔒 Security & Legal Awareness
Q26. Are ethics and societal concerns taught?
 A: Yes, COMP 401: Ethics for Computing Professionals.
Q27. What courses cover information security standards?
 A: CSCS 465: Information Security Standards and Regulations

🧪 Lab Course Identification
Q28. Which core courses include lab components?
 A: Examples include:
●COMP 102, COMP 111, COMP 200

●COMP 213 (Database)

●COMP 301 (Operating Systems)


🧾 Prerequisites
Q29. Do courses have prerequisites?
 A: Yes. For example:
●COMP 111 requires COMP 102

●COMP 200 requires COMP 111 & COMP 113

●CSCS 460 requires COMP 200 & CSCS 202


🏆 Career and Academic Opportunities
Q30. What can I do after this degree?
 A: You can pursue jobs in the tech industry or graduate studies in areas like AI, cybersecurity, data science, and more.
Q1. What is the prerequisite for COMP 111: Programming II?
 A: COMP 102: Programming I
Q2. What do I need to take COMP 200: Data Structures and Algorithms?
 A: You must have completed COMP 111 and COMP 113.
Q3. What is required before taking COMP 301: Operating Systems?
 A: COMP 200 and COMP 300
Q4. What are the prerequisites for COMP 300: Computer Organization with Assembly Language?
 A: COMP 111 and COMP 206
Q5. What is the prerequisite for COMP 303: Design and Analysis of Algorithms?
 A: COMP 200
Q6. Can I take COMP 213: Database Systems directly?
 A: No, you must complete COMP 200 first.
Q7. What’s the requirement for COMP 220: Software Engineering?
 A: COMP 200

🧠 Theoretical Courses
Q8. What’s the prerequisite for COMP 302: Theory of Automata?
 A: COMP 200
Q9. What do I need to take COMP 451: Compiler Construction?
 A: COMP 302
Q10. What’s needed to study COMP 410: Parallel and Distributed Computing?
 A: COMP 301

🕸️ Networks, AI & Security
Q11. What’s the prerequisite for COMP 311: Computer Networks?
 A: COMP 301
Q12. What do I need before taking COMP 360: Introduction to Artificial Intelligence?
 A: COMP 200
Q13. What are the prerequisites for COMP 421: Information Security?
 A: COMP 311 and STAT 115

💡 Electives & Advanced Topics
Q14. What do I need for CSCS 290: Java Programming?
 A: COMP 111
Q15. What’s the prerequisite for CSCS 306: Embedded Systems?
 A: COMP 111 and COMP 206
Q16. What do I need before taking CSCS 321: Cyber Security?
 A: COMP 200
Q17. Can I take CSCS 342: Web Application Development directly?
 A: No, you must complete COMP 213 and COMP 220.
Q18. What is required for CSCS 351: Software Quality Assurance?
 A: COMP 220
Q19. What are the prerequisites for CSCS 352: Object-Oriented Analysis and Design?
 A: COMP 220
Q20. What’s needed for CSCS 366: Natural Language Processing?
 A: COMP 200 and STAT 115
Q21. Can I take CSCS 368: Data Visualization?
 A: Yes, after COMP 200 and STAT 115
Q22. What’s the prerequisite for CSCS 453: Computer Graphics?
 A: COMP 200 and CSCS 202
Q23. What should I take before CSCS 454: Reinforcement Learning?
 A: COMP 360
Q24. What do I need to study CSCS 455: Data Mining and Warehousing?
 A: COMP 213 and STAT 115
Q25. Can I take CSCS 456: Deep Learning directly?
 A: No, prerequisites are COMP 200 and STAT 115
Q26. What are the prerequisites for CSCS 457: Computer Vision?
 A: COMP 200 and CSCS 202
Q27. What’s required for CSCS 460: Machine Learning?
 A: COMP 200 and CSCS 202
Q28. Can I study CSCS 461: Principles of Programming Languages?
 A: Yes, after completing COMP 303
Q29. What are the requirements for CSCS 462: Social Engineering and Insider Threats?
 A: COMP 303
Q30. What’s the prerequisite for CSCS 465: Information Security Standards and Regulations?
 A: COMP 303
Q31. What do I need for CSCS 466: Wireless Networks?
 A: COMP 311
Q32. Can I take CSCS 468: Mobile App Development?
 A: Yes, but you must first complete CSCS 290
Q33. What is required for CSCS 470: Game Development?
 A: CSCS 220
Q34. Can I take CSCS 475: Technology Entrepreneurship directly?
 A: No, you need COMP 220
Q35. What is required to study CSCS 440: Systems Programming?
 A: COMP 301
Q36. What’s needed for COMP 405: Human-Computer Interaction?
 A: COMP 220
Q37. What are the prerequisites for COMP 452: Computer Architecture?
 A: COMP 301
Q1. What courses should I take in my first semester of BS CS?
 A:
●COMP 102: Programming I

●COMP 113: Discrete Mathematics

●MATH 111: Calculus and Analytic Geometry

●CSCS 100: Introduction to Computing (General Ed – Freshmen Only)

●One General Education course (e.g. English, Social Sciences)


💠 Second Semester (Freshman - Spring)
Q2. What courses should I take in my second semester?
 A:
●COMP 111: Programming II

●CSCS 105: Basic Electronics

●STAT 115: Probability and Statistics

●One General Education course

●One University Elective or CS Elective


💠 Third Semester (Sophomore - Fall)
Q3. What courses should I study in the third semester?
 A:
●COMP 200: Data Structures and Algorithms

●COMP 206: Digital Logic Design

●CSCS 201: Multivariate Calculus

●One General Education course

●One University Elective or CS Elective


💠 Fourth Semester (Sophomore - Spring)
Q4. What are the recommended courses for the fourth semester?
 A:
●COMP 213: Database Systems

●COMP 220: Software Engineering

●CSCS 202: Computational Linear Algebra

●CSCS 203: Differential Equations

●One General Education course


💠 Fifth Semester (Junior - Fall)
Q5. What should I study in the fifth semester of CS?
 A:
●COMP 300: Computer Organization with Assembly Language

●COMP 301: Operating Systems

●CSCS 320: Numerical Computing

●One Computing Elective

●One General Education course


💠 Sixth Semester (Junior - Spring)
Q6. What courses should I take in the sixth semester?
 A:
●COMP 302: Theory of Automata

●COMP 303: Design and Analysis of Algorithms

●COMP 311: Computer Networks

●One Computing Elective

●One General Education course


💠 Seventh Semester (Senior - Fall)
Q7. What courses are ideal for the seventh semester?
 A:
●COMP 360: Artificial Intelligence

●COMP 421: Information Security

●COMP 497A: Senior Project (Part A)

●One Computing Elective

●COMP 401: Ethics for Computing Professionals (1 credit)


💠 Eighth Semester (Senior - Spring)
Q8. What should I enroll in for my final semester?
 A:
●COMP 410: Parallel and Distributed Computing

●COMP 451: Compiler Construction

●COMP 497B: Senior Project (Part B)

●One Computing Elective

●One General Education course (if pending)


❓ General Course Planning FAQs
Q9. When should I start taking electives?
 A: You can start taking electives from the fifth semester onwards once core foundations are in place.
Q10. When can I take the Senior Project (COMP 497)?
 A: You must have completed COMP 213 and COMP 220 and be in your final year (senior standing).
Q11. When should I take COMP 360: Artificial Intelligence?
 A: In your seventh semester after completing COMP 200.
Q12. What is the last core course I should take?
 A: Typically, COMP 451: Compiler Construction and COMP 410: Parallel and Distributed Computing in the final semester.
Q1. I’ve completed COMP 111. What courses can I take now?
 A:
●COMP 200: Data Structures and Algorithms

●COMP 300: Computer Organization with Assembly Language

●CSCS 290: Java Programming

●CSCS 306: Embedded Systems


✅ If I’ve completed COMP 200: Data Structures and Algorithms...
Q2. I’ve studied COMP 200. Which courses can I take next?
 A:
●COMP 213: Database Systems

●COMP 220: Software Engineering

●COMP 302: Theory of Automata

●COMP 303: Design and Analysis of Algorithms

●COMP 360: Introduction to Artificial Intelligence

●CSCS 321: Cyber Security

●CSCS 366: Natural Language Processing (also needs STAT 115)

●CSCS 368: Data Visualization (also needs STAT 115)

●CSCS 451: Introduction to Robotics

●CSCS 456: Deep Learning (also needs STAT 115)

●CSCS 460: Machine Learning (also needs CSCS 202)

●CSCS 457: Computer Vision (also needs CSCS 202)


✅ If I’ve completed COMP 220: Software Engineering...
Q3. I’ve completed COMP 220. What can I study next?
 A:
●COMP 401: Ethics for Computing Professionals

●CSCS 313: Software Requirements Engineering

●CSCS 351: Software Quality Assurance

●CSCS 352: Object-Oriented Analysis & Design

●CSCS 405: Software Project Management

●CSCS 470: Game Development

●CSCS 475: Technology Entrepreneurship

●COMP 497A: Senior Project (if you also completed COMP 213)


✅ If I’ve completed COMP 301: Operating Systems...
Q4. I’ve completed COMP 301. What courses are open to me now?
 A:
●COMP 311: Computer Networks

●COMP 410: Parallel and Distributed Computing

●CSCS 440: Systems Programming

●COMP 452: Computer Architecture


✅ If I’ve completed COMP 213: Database Systems...
Q5. I’ve completed COMP 213. Which electives can I now take?
 A:
●CSCS 342: Web Application Development (also needs COMP 220)

●CSCS 455: Data Mining and Warehousing (also needs STAT 115)

●CSCS 367: Blockchain Technologies and Applications (also needs COMP 303 & COMP 311)


✅ If I’ve completed COMP 303: Design and Analysis of Algorithms...
Q6. I’ve done COMP 303. What courses can I take next?
 A:
●CSCS 461: Principles of Programming Languages

●CSCS 462: Social Engineering and Insider Threats

●CSCS 465: Information Security Standards and Regulations

●CSCS 367: Blockchain Technologies (also needs COMP 213 & COMP 311)


✅ If I’ve completed COMP 311: Computer Networks...
Q7. What courses can I take after COMP 311?
 A:
●COMP 421: Information Security (also needs STAT 115)

●CSCS 466: Wireless Networks

●CSCS 367: Blockchain Technologies and Applications (also needs COMP 303 & COMP 213)


✅ If I’ve completed COMP 360: AI...
Q8. What’s next after COMP 360: Artificial Intelligence?
 A:
●CSCS 454: Reinforcement Learning


✅ If I’ve completed CSCS 290: Java Programming...
Q9. What can I take after CSCS 290?
 A:
●CSCS 468: Mobile Application Development
Q1. What is the BS Computer Science program about?
 A: The BS Computer Science program provides a solid foundation in computer science theory and practical skills. It prepares students to solve real-world computing problems and pursue careers in tech or further studies.
Q2. How long is the BS CS degree?
 A: It is a 4-year undergraduate program.
Q3. Is this degree accredited?
 A: Yes, it is accredited by the National Computing Education Accreditation Council (NCEAC) under HEC.
Q4. What kind of jobs can I get after graduating?
 A: Graduates can work as software engineers, data analysts, cybersecurity experts, AI engineers, app developers, and more.
Q5. Can I apply for a Master's after this degree?
 A: Yes, the program is designed to prepare students for graduate studies in computer science and related fields.

🧠 Learning & Skills
Q6. What skills will I gain from this program?
 A: You'll learn programming, algorithms, AI, cybersecurity, software engineering, databases, data science, and teamwork/project skills.
Q7. Will I learn programming in this degree?
 A: Yes! You’ll start with Programming I and II and build up to advanced programming and development courses.
Q8. Is AI or machine learning included in the curriculum?
 A: Yes. COMP 360 covers AI, and you can take electives in Machine Learning, Deep Learning, and Reinforcement Learning.
Q9. Will I get to work on real projects?
 A: Yes, in your final year you’ll complete a Senior Project where you develop a complete software product.
Q10. What kind of final year project do we do?
 A: Projects can range from AI apps to web platforms to cybersecurity tools—anything that solves a real-world computing problem.

🧾 Course Requirements
Q11. How many total credit hours do I need to graduate?
 A: You need to complete 132 credit hours.
Q12. How many courses do I have to take in total?
 A: You’ll take around 34–36 courses, including core, supporting, elective, and general education courses.
Q13. How many electives can I choose?
 A: You must complete at least 4 computing electives (12 credit hours).
Q14. Can you tell me about the core courses?
 A: Core courses include Programming, Data Structures, Operating Systems, Algorithms, AI, Software Engineering, and more.
Q15. Are all courses 3 credit hours?
 A: Most are, but some like Programming I & II and Data Structures are 4 credit hour lab courses. The Senior Project is 6 credits total.

📆 Semester Planning
Q16. What courses should I take in my first semester?
 A: COMP 102, COMP 113, MATH 111, CSCS 100 (Freshman only), and a general education course.
Q17. Which courses are recommended in the second semester?
 A: COMP 111, STAT 115, CSCS 105, and a university elective or general education course.
Q18. Can you help me plan my next semester?
 A: Sure! Tell me which courses you’ve completed, and I’ll recommend what to take next.
Q19. Which course should I take after COMP 111?
 A: You can take COMP 200, COMP 300, CSCS 290, or CSCS 306 depending on your interests.
Q20. When should I take my electives?
 A: Usually from the fifth semester onward, once you've completed foundational courses.

✅ Prerequisites & Eligibility
Q21. What are the prerequisites for AI?
 A: You need to complete COMP 200 to take COMP 360 (AI).
Q22. Can I take Web Development without Database Systems?
 A: No, you need to complete COMP 213 and COMP 220 first.
Q23. What should I study before Compiler Construction?
 A: You need to complete COMP 302.
Q24. What can I study if I’ve already done COMP 200?
 A: You can take COMP 213, COMP 220, COMP 302, COMP 303, COMP 360, and many electives like ML, NLP, and Vision.
Q25. Do I need to complete COMP 220 before taking Software Engineering electives?
 A: Yes, it’s required for most software-related electives.

📚 Electives & Specializations
Q26. Can I specialize in Data Science?
 A: Yes. You can take electives like Machine Learning, Data Mining, Visualization, and Deep Learning.
Q27. Are there any electives in Cybersecurity?
 A: Yes. COMP 421, CSCS 321, CSCS 462, and CSCS 465 focus on cybersecurity and related standards.
Q28. Is there a course for game development?
 A: Yes. CSCS 470: Game Development.
Q29. What elective should I take if I’m interested in mobile apps?
 A: CSCS 468: Mobile Application Development.
Q30. Are there any courses on blockchain?
 A: Yes, CSCS 367: Blockchain Technologies and Applications.

🔄 Transfers & Policies
Q31. Can I transfer into BS CS from another program?
 A: Yes, if you have a CGPA of 3.0 or above, relevant background, and meet seat availability and chairperson approval.
Q32. What CGPA is needed to transfer into Computer Science?
 A: A minimum CGPA of 3.0.
Q33. I’m from another major. Can I take a CS course?
 A: You can take CSCS 100 freely. For other courses, you’ll need permission from the department chair.
Q34. What’s CSCS 100 and who can take it?
 A: It’s a general introduction to computing for freshmen. CS students can take it in the first year, and non-CS students can take it any time.
Q35. Do I need permission to take a CS course if I’m not a CS student?
 A: Yes, you need written permission and will be admitted during the add/drop period if seats are available.

🧑‍🏫 Help & Advising
Q36. Can you help me choose my electives?
 A: Absolutely! Tell me your interests (AI, Security, Apps, etc.), and I’ll suggest suitable electives.
Q37. I want to prepare for grad school—what electives should I take?
 A: Focus on research-heavy electives like Machine Learning, Deep Learning, NLP, and Data Mining.
Q38. Which courses should I focus on if I want to go into AI?
 A: Start with COMP 360, then choose electives like CSCS 460, CSCS 456, CSCS 454, and CSCS 366.
Q39. What’s the best semester to take Data Structures?
 A: Ideally in your third semester (second year, fall).
Q40. Is there anyone I can talk to for academic advising?
 A: Yes, you can consult the Computer Science Department Chair or your assigned academic advisor.
"""

def extract_qa_pairs(text):
    qa_pairs = []
    # Regex to capture Q-number and question
    pattern = r'(Q\d+\..*?)(?=Q\d+\.|\Z)'
    sections = re.split(r'📘 .+|📋 .+|🎯 .+|🧠 .+|📈 .+|🔁 .+|📚 .+|🛠️ .+|🔒 .+|🧪 .+|🧾 .+|🏆 .+|💠 .+|❓ .+|✅ .+|🔄 .+|🧑‍🏫 .+', text)
    
    for section in sections:
        matches = re.findall(pattern, section, re.DOTALL)
        for match in matches:
            if "?" not in match: 
                continue
            parts = match.split('?', 1)
            question = parts[0].strip()
            answer = parts[1].replace('A:', '').strip()
            qa_pairs.append((question, answer))
    return qa_pairs

qa_pairs = extract_qa_pairs(document)
questions = [q for q, a in qa_pairs]
answers = [a for q, a in qa_pairs]

vectorizer = TfidfVectorizer(stop_words='english')
tfidf_matrix = vectorizer.fit_transform(questions)

def get_answer(query, threshold=0.25):
    query_vec = vectorizer.transform([query])
    cos_sim = cosine_similarity(query_vec, tfidf_matrix)
    best_match_idx = np.argmax(cos_sim)
    
    if cos_sim[0, best_match_idx] < threshold:
        return "I couldn't find a clear answer. Try rephrasing or ask about:\n- Program structure\n- Course prerequisites\n- Credit hours\n- Electives"
    return answers[best_match_idx]

while True:
    user_query = input("Ask a question about the BS Computer Science program: ")
    if user_query.lower() in ['exit', 'quit']:
        break
    response = get_answer(user_query)
    print(response)
# print(get_answer("How many credit hours needed?"))
# # Output: A total of 132 credit hours are required.

# print(get_answer("Prerequisites for AI course?"))
# # Output: COMP 200: Data Structures and Algorithms

# print(get_answer("Can I transfer from another program?"))
# # Output: Yes, if you have: ●Required T-score ●3.0 CGPA or higher ●Relevant academic background...