// Summaries of the fictional DEMONSTRATION documents in backend/sample_content.py.
// They are not official LPU rules.
export interface Rule {
  title: string
  value: string
  detail: string
  source: string
  ask: string
}

export interface RegulationGroup {
  id: string
  label: string
  intro: string
  rules: Rule[]
}

export const regulationGroups: RegulationGroup[] = [
  {
    id: 'attendance',
    label: 'Attendance',
    intro: 'How much attendance is needed, and what happens when it falls short.',
    rules: [
      { title: 'Minimum attendance', value: '75%', detail: 'Required in every course to sit the end-term examination. Labs need 80%.', source: 'Attendance Policy, p. 1', ask: 'What is the minimum attendance required to sit the end-term exam?' },
      { title: 'Condonation window', value: '65–74%', detail: 'Can apply with documented reasons and a fee of INR 500 per course. Allowed once per semester per course.', source: 'Attendance Policy, p. 1', ask: 'Can attendance shortage be condoned and what is the fee?' },
      { title: 'Below 65%', value: 'NE grade', detail: 'Not condonable. The student gets the Not Eligible grade and repeats the course.', source: 'Attendance Policy, p. 1', ask: 'What happens if my attendance is below 65%?' },
      { title: 'Medical certificate', value: '7 working days', detail: 'Submit it after returning to class. Approved leave does not raise the percentage by itself.', source: 'Attendance Policy, p. 2', ask: 'How long do I have to submit a medical certificate?' },
    ],
  },
  {
    id: 'examination',
    label: 'Examination',
    intro: 'Marks structure, hall conduct, re-evaluation and make-up exams.',
    rules: [
      { title: 'Marks split', value: '50 + 50', detail: '50 internal marks (mid-term 20, assignments 15, quizzes 10, participation 5) and 50 end-term marks.', source: 'Examination Guidelines, p. 1', ask: 'How are the 100 marks divided between internal and end-term?' },
      { title: 'Passing criteria', value: '40% / 35%', detail: 'At least 40% aggregate and 35% in the end-term examination.', source: 'Examination Guidelines, p. 1', ask: 'What are the passing marks for a course?' },
      { title: 'Late entry', value: '30 minutes', detail: 'No entry after 30 minutes from the start. No leaving in the first 45 minutes.', source: 'Examination Guidelines, p. 1', ask: 'Can I enter the exam hall late?' },
      { title: 'Re-evaluation', value: '5 working days', detail: 'Apply after results are declared. Fee is INR 500 per course and the outcome is final.', source: 'Examination Guidelines, p. 2', ask: 'How do I apply for re-evaluation and what is the fee?' },
    ],
  },
  {
    id: 'grading',
    label: 'Grading',
    intro: 'The 10-point scale and how SGPA and CGPA are calculated.',
    rules: [
      { title: 'Top grade', value: 'O = 10', detail: '90–100 marks. A+ is 9 points (80–89) and A is 8 points (70–79).', source: 'Grading and CGPA Policy, p. 1', ask: 'What are the grade points for each grade?' },
      { title: 'Fail grade', value: 'F < 40', detail: 'Below 40 marks gives 0 grade points and the course must be repeated.', source: 'Grading and CGPA Policy, p. 1', ask: 'Which marks lead to an F grade?' },
      { title: 'SGPA formula', value: 'Σ(c × g) / Σc', detail: 'Credits multiplied by grade points, divided by total credits. Worked example gives 8.3.', source: 'Grading and CGPA Policy, p. 2', ask: 'How is SGPA calculated?' },
      { title: 'Percentage', value: 'CGPA × 9.5', detail: 'First Class with Distinction needs a CGPA of 8.0 or above.', source: 'Grading and CGPA Policy, p. 2', ask: 'How do I convert CGPA to percentage?' },
    ],
  },
  {
    id: 'credits',
    label: 'Credits',
    intro: 'Degree requirements, semester load and probation.',
    rules: [
      { title: 'Credits to graduate', value: '160', detail: '96 core, 24 program electives, 12 open electives, 12 humanities and management, 16 project and internship.', source: 'Academic Regulations, p. 1', ask: 'How many credits are needed for the degree and how are they distributed?' },
      { title: 'Semester load', value: '20–24', detail: 'Students with CGPA below 6.0 may take at most 18 credits.', source: 'Academic Regulations, p. 1', ask: 'What is the maximum credit load per semester?' },
      { title: 'Add or drop', value: '10 working days', detail: 'From the start of the semester. Withdrawal is not allowed after the mid-term.', source: 'Academic Regulations, p. 2', ask: 'Until when can I add or drop a course?' },
      { title: 'Probation', value: 'CGPA < 5.0', detail: 'Counselling is mandatory. Two consecutive semesters reduce the credit load.', source: 'Academic Regulations, p. 2', ask: 'When am I placed on academic probation?' },
    ],
  },
  {
    id: 'guidelines',
    label: 'Assignments',
    intro: 'Submission format, deadlines, similarity limits and AI tool use.',
    rules: [
      { title: 'Late penalty', value: '10% per day', detail: 'Up to 3 days. After that the assignment receives zero marks.', source: 'Assignment Guidelines, p. 1', ask: 'What is the penalty for late assignment submission?' },
      { title: 'Similarity limit', value: '20%', detail: '21–40% allows one resubmission at 50% maximum. Above 40% goes to an integrity case.', source: 'Assignment Guidelines, p. 1', ask: 'What similarity percentage is allowed in assignments?' },
      { title: 'File naming', value: 'RegNo_Course_A#', detail: 'For example 12345678_CSE301_A2.pdf, submitted on the LMS.', source: 'Assignment Guidelines, p. 1', ask: 'What file name format should I use for assignments?' },
      { title: 'AI tool use', value: 'Disclose it', detail: 'Undisclosed AI-generated content is treated as academic misconduct.', source: 'Assignment Guidelines, p. 2', ask: 'Can I use AI tools for my assignments?' },
    ],
  },
]
