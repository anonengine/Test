#!/usr/bin/env python3
"""
Resume Keyword Optimizer

A tool that optimizes resumes by replacing generic words with relevant keywords
from job descriptions to improve ATS (Applicant Tracking System) compatibility.
"""

import re
import sys
from collections import Counter
from typing import List, Dict, Set, Tuple


class ResumeOptimizer:
    """Optimizes resumes by extracting and replacing keywords from job descriptions."""

    # Common stop words to filter out
    STOP_WORDS = {
        'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from', 'has',
        'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the', 'to', 'was',
        'will', 'with', 'the', 'this', 'but', 'they', 'have', 'had', 'what',
        'when', 'where', 'who', 'which', 'why', 'how', 'all', 'each', 'every',
        'both', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
        'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'can',
        'just', 'should', 'now', 'our', 'your', 'their'
    }

    # Technical and professional terms that should be prioritized
    TECHNICAL_INDICATORS = {
        'experience', 'skills', 'proficient', 'expert', 'advanced', 'knowledge',
        'certification', 'certified', 'degree', 'bachelor', 'master', 'phd',
        'development', 'management', 'analysis', 'design', 'implementation'
    }

    def __init__(self, baseline_resume: str):
        """
        Initialize the optimizer with a baseline resume.

        Args:
            baseline_resume: The original resume text
        """
        self.baseline_resume = baseline_resume
        self.resume_words = self._extract_words(baseline_resume)

    def _extract_words(self, text: str) -> Set[str]:
        """
        Extract words from text, converting to lowercase.

        Args:
            text: Input text

        Returns:
            Set of words in lowercase
        """
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        return set(words)

    def _extract_phrases(self, text: str, n: int = 2) -> List[str]:
        """
        Extract n-word phrases from text.

        Args:
            text: Input text
            n: Number of words in phrase

        Returns:
            List of phrases
        """
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        phrases = []
        for i in range(len(words) - n + 1):
            phrase = ' '.join(words[i:i+n])
            phrases.append(phrase)
        return phrases

    def extract_keywords(self, job_description: str, top_n: int = 20) -> List[Tuple[str, int]]:
        """
        Extract important keywords from job description.

        Args:
            job_description: The job description text
            top_n: Number of top keywords to return

        Returns:
            List of (keyword, frequency) tuples
        """
        # Extract words
        words = re.findall(r'\b[a-zA-Z]+\b', job_description.lower())

        # Filter out stop words and short words
        filtered_words = [
            word for word in words
            if word not in self.STOP_WORDS and len(word) > 3
        ]

        # Count frequencies
        word_freq = Counter(filtered_words)

        # Boost technical terms
        for word in word_freq:
            if word in self.TECHNICAL_INDICATORS:
                word_freq[word] *= 2

        # Get top keywords
        top_keywords = word_freq.most_common(top_n)

        return top_keywords

    def extract_key_phrases(self, job_description: str, top_n: int = 10) -> List[Tuple[str, int]]:
        """
        Extract important 2-3 word phrases from job description.

        Args:
            job_description: The job description text
            top_n: Number of top phrases to return

        Returns:
            List of (phrase, frequency) tuples
        """
        # Extract 2-word and 3-word phrases
        bigrams = self._extract_phrases(job_description, 2)
        trigrams = self._extract_phrases(job_description, 3)

        all_phrases = bigrams + trigrams

        # Filter out phrases with stop words
        filtered_phrases = [
            phrase for phrase in all_phrases
            if not any(word in self.STOP_WORDS for word in phrase.split())
        ]

        phrase_freq = Counter(filtered_phrases)

        return phrase_freq.most_common(top_n)

    def find_replacement_opportunities(
        self,
        keywords: List[Tuple[str, int]]
    ) -> Dict[str, List[str]]:
        """
        Find words in resume that could be replaced with job description keywords.

        Args:
            keywords: List of (keyword, frequency) tuples from job description

        Returns:
            Dictionary mapping resume words to potential replacements
        """
        opportunities = {}

        for keyword, _ in keywords:
            # Skip if keyword already in resume
            if keyword in self.resume_words:
                continue

            # Find similar words in resume that could be replaced
            # This is a simple implementation - could be enhanced with synonyms
            for resume_word in self.resume_words:
                # Check for partial matches or related terms
                if (len(resume_word) > 4 and len(keyword) > 4 and
                    (keyword[:4] == resume_word[:4] or
                     keyword[-4:] == resume_word[-4:])):
                    if resume_word not in opportunities:
                        opportunities[resume_word] = []
                    if keyword not in opportunities[resume_word]:
                        opportunities[resume_word].append(keyword)

        return opportunities

    def optimize_resume(
        self,
        job_description: str,
        auto_replace: bool = False
    ) -> Tuple[str, Dict[str, any]]:
        """
        Optimize resume based on job description.

        Args:
            job_description: The job description text
            auto_replace: If True, automatically replace words; if False, suggest only

        Returns:
            Tuple of (optimized_resume, analysis_dict)
        """
        # Extract keywords from job description
        keywords = self.extract_keywords(job_description)
        phrases = self.extract_key_phrases(job_description)

        # Find words missing from resume
        jd_words = self._extract_words(job_description)
        missing_important_words = [
            word for word, freq in keywords
            if word not in self.resume_words
        ]

        # Find replacement opportunities
        opportunities = self.find_replacement_opportunities(keywords)

        # Create analysis
        analysis = {
            'top_keywords': keywords[:10],
            'top_phrases': phrases[:5],
            'missing_keywords': missing_important_words[:15],
            'replacement_opportunities': opportunities
        }

        # If auto_replace is enabled, perform replacements
        optimized_resume = self.baseline_resume

        if auto_replace and opportunities:
            for old_word, new_words in opportunities.items():
                if new_words:
                    # Use the first suggested replacement
                    new_word = new_words[0]
                    # Replace whole words only (case-insensitive, preserve case)
                    pattern = re.compile(r'\b' + re.escape(old_word) + r'\b', re.IGNORECASE)

                    def replace_preserve_case(match):
                        text = match.group()
                        if text.isupper():
                            return new_word.upper()
                        elif text[0].isupper():
                            return new_word.capitalize()
                        else:
                            return new_word.lower()

                    optimized_resume = pattern.sub(replace_preserve_case, optimized_resume)

        return optimized_resume, analysis


def print_analysis(analysis: Dict[str, any]):
    """Print the analysis in a readable format."""
    print("\n" + "="*70)
    print("RESUME OPTIMIZATION ANALYSIS")
    print("="*70)

    print("\n📊 TOP KEYWORDS FROM JOB DESCRIPTION:")
    print("-" * 70)
    for i, (keyword, freq) in enumerate(analysis['top_keywords'], 1):
        status = "✓ In resume" if keyword in analysis.get('resume_words', set()) else "✗ Missing"
        print(f"{i:2d}. {keyword:20s} (appears {freq}x)")

    print("\n🔑 KEY PHRASES:")
    print("-" * 70)
    for i, (phrase, freq) in enumerate(analysis['top_phrases'], 1):
        print(f"{i:2d}. {phrase:30s} (appears {freq}x)")

    print("\n⚠️  MISSING IMPORTANT KEYWORDS:")
    print("-" * 70)
    if analysis['missing_keywords']:
        for i, keyword in enumerate(analysis['missing_keywords'], 1):
            print(f"{i:2d}. {keyword}")
    else:
        print("None - Great job! Your resume covers the key terms.")

    print("\n💡 SUGGESTED REPLACEMENTS:")
    print("-" * 70)
    if analysis['replacement_opportunities']:
        for old_word, new_words in list(analysis['replacement_opportunities'].items())[:10]:
            replacements = ', '.join([f"'{nw}'" for nw in new_words[:3]])
            print(f"  '{old_word}' → {replacements}")
    else:
        print("No automatic replacements suggested.")

    print("\n" + "="*70)


def main():
    """Main function to run the resume optimizer."""
    print("="*70)
    print("        RESUME KEYWORD OPTIMIZER")
    print("="*70)
    print("\nThis tool optimizes your resume by analyzing job descriptions")
    print("and suggesting keyword improvements for better ATS compatibility.\n")

    # Get baseline resume
    print("Step 1: Load your baseline resume")
    print("-" * 70)
    resume_file = input("Enter path to your resume file (or press Enter for example): ").strip()

    if not resume_file or resume_file == "":
        resume_file = "baseline_resume.txt"
        print(f"Using default: {resume_file}")

    try:
        with open(resume_file, 'r', encoding='utf-8') as f:
            baseline_resume = f.read()
        print(f"✓ Loaded resume ({len(baseline_resume)} characters)")
    except FileNotFoundError:
        print(f"✗ Error: Could not find file '{resume_file}'")
        print("\nPlease create a baseline_resume.txt file with your resume content.")
        sys.exit(1)

    # Initialize optimizer
    optimizer = ResumeOptimizer(baseline_resume)

    # Get job description
    print("\n\nStep 2: Provide job description")
    print("-" * 70)
    jd_file = input("Enter path to job description file (or press Enter for example): ").strip()

    if not jd_file or jd_file == "":
        jd_file = "job_description.txt"
        print(f"Using default: {jd_file}")

    try:
        with open(jd_file, 'r', encoding='utf-8') as f:
            job_description = f.read()
        print(f"✓ Loaded job description ({len(job_description)} characters)")
    except FileNotFoundError:
        print(f"✗ Error: Could not find file '{jd_file}'")
        print("\nPlease create a job_description.txt file with the job posting content.")
        sys.exit(1)

    # Analyze and optimize
    print("\n\nStep 3: Analyzing and optimizing...")
    print("-" * 70)

    optimized_resume, analysis = optimizer.optimize_resume(job_description, auto_replace=False)

    # Show analysis
    print_analysis(analysis)

    # Ask if user wants to apply changes
    print("\n\nWould you like to:")
    print("1. Save analysis to file")
    print("2. Generate optimized resume with auto-replacements")
    print("3. Both")
    print("4. Exit")

    choice = input("\nEnter choice (1-4): ").strip()

    if choice in ['1', '3']:
        with open('resume_analysis.txt', 'w', encoding='utf-8') as f:
            f.write("RESUME OPTIMIZATION ANALYSIS\n")
            f.write("="*70 + "\n\n")
            f.write("TOP KEYWORDS:\n")
            for keyword, freq in analysis['top_keywords']:
                f.write(f"  - {keyword} (appears {freq}x)\n")
            f.write("\nMISSING KEYWORDS:\n")
            for keyword in analysis['missing_keywords']:
                f.write(f"  - {keyword}\n")
        print("\n✓ Analysis saved to 'resume_analysis.txt'")

    if choice in ['2', '3']:
        optimized_resume, _ = optimizer.optimize_resume(job_description, auto_replace=True)
        with open('optimized_resume.txt', 'w', encoding='utf-8') as f:
            f.write(optimized_resume)
        print("✓ Optimized resume saved to 'optimized_resume.txt'")

    print("\n" + "="*70)
    print("Thank you for using Resume Keyword Optimizer!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
