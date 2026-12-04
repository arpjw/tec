"""Volume I: The Epistemic Century. Content for the series template, plus the Founder's Edition."""
from pathlib import Path

NUMBER = 1
TITLE = "The Epistemic Century"
TITLE_LINES = ("The", "Epistemic", "Century")  # italic article, then the caps lines
AUTHOR = "Arya Somu"
DEK = "How AI could change the institutions that generate, test, fund, and act on claims."
SOURCE = Path(__file__).resolve().parent.parent / "src" / "essay.html"
FIRST_PUBLISHED = "October 11, 2026, at <span class=\"url\">theepistemiccentury.com/writing/the-epistemic-century</span>"
PRINTED = "December 2026"
COPYRIGHT_YEAR = 2026
MOTTO = "The Future Belongs to Those Who Understand It"
IMPRINT = "The Epistemic Century is a private investment and research firm founded by Arya Somu in November 2026."
PUBLISHER = "The Epistemic Century LLC"

# Optional front matter: set PREFACE or DEDICATION to None to omit the section.
PREFACE_TITLE = "Founder&rsquo;s Preface"
PREFACE_SIGN = f"<span class=\"caps\">{AUTHOR}</span><br>Founder, {TITLE}<br><em>December 2026</em>"
PREFACE = """\
<p>Every endeavor begins with a conviction. Mine is that the pursuit of understanding is among the most consequential undertakings of our time.</p>
<p>We live at an extraordinary juncture in human history. The instruments through which we acquire knowledge, exercise judgment, and shape the future are undergoing a fundamental transformation. Developments that once unfolded over generations increasingly unfold within years, and sometimes months. Yet our capacity to understand these changes has not necessarily advanced in proportion to their magnitude.</p>
<p><em>The Epistemic Century</em> was conceived in response to this condition.</p>
<p>It is founded on the belief that the defining advantage of the century ahead will not simply belong to those who possess the greatest resources, the most powerful technologies, or the deepest institutions, but to those who most accurately understand the world as it is becoming.</p>
<p>This publication is an attempt to cultivate that understanding. It is an independent intellectual undertaking concerned with the intersection of technology, economics, science, institutions, and the future of human civilization. Its purpose is neither to defend a predetermined worldview nor to offer certainty where none exists. Rather, it is to examine consequential questions with intellectual independence, methodological rigor, and a willingness to revise even the most deeply held convictions.</p>
<p>I do not expect every argument advanced in these pages to withstand the passage of time. Indeed, I hope that future volumes will reveal where earlier ones fell short. The value of this undertaking will not be measured by the preservation of its conclusions, but by the quality of its inquiry and its capacity for intellectual evolution.</p>
<p>These volumes are intended to constitute a continuing record of that process. Each will capture a particular moment in my understanding of the world, informed by the evidence available, the questions that seemed most pressing, and the possibilities that appeared most consequential at the time of writing.</p>
<p>The decision to preserve these works in physical form is deliberate. In an age characterized by the abundance and impermanence of information, there remains something meaningful about committing one&rsquo;s ideas to an object that cannot be silently revised. A printed volume is a permanent record of what its author believed, questioned, and considered worthy of attention at a particular point in history. It imposes a certain accountability upon the act of writing.</p>
<p>This inaugural edition is limited to three copies. They are reserved for the people whose friendship, encouragement, and belief have helped make this undertaking possible. Long before its ambitions could be articulated with any precision, these individuals afforded me the confidence and freedom to pursue them.</p>
<p>It is impossible to know, at the beginning of such an endeavor, what it will ultimately become. These pages may one day represent the modest origins of something considerably larger, or they may remain simply the earliest record of a lifelong intellectual pursuit. Either outcome would give them meaning.</p>
<p>What matters is that the pursuit has begun.</p>
<p>May the volumes that follow be more rigorous than those that precede them, may their conclusions be held with proportionate conviction, and may the search for understanding remain greater than the desire to be proven right.</p>
"""
DEDICATION = """\
<p>To the people who believed in me<br>long before I had anything to show for it.</p>
<p>Whatever comes of this endeavor,<br>you are part of its beginning.</p>
"""

# Founder's Edition: everything edition-specific. Set EDITION = None for a standard printing.
EDITION = dict(
    name="Founder&rsquo;s Edition",
    copies=3,
    copies_word="three",
    notice="Printed in an edition of three numbered copies for private circulation. Not for sale.",
    footer="Not for Sale &middot; MMXXVI",
)
