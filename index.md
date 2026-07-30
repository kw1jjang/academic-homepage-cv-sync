---
layout: default
title: Home
nav_order: 1
description: "Bokdol Lee"
permalink: /
---

<script>
function toggleSection(id, btnId, showAllText, showSelectedText) {
  var sel = document.getElementById(id + '-selected');
  var full = document.getElementById(id + '-full');
  var btn = document.getElementById(btnId);
  if (full.style.display === 'none') {
    full.style.display = 'block'; sel.style.display = 'none';
    btn.textContent = showSelectedText;
  } else {
    full.style.display = 'none'; sel.style.display = 'block';
    btn.textContent = showAllText;
  }
}
function togglePubs() { toggleSection('pub', 'pub-toggle-btn', 'Show all', 'Show selected'); }
function toggleTalks() { toggleSection('talk', 'talk-toggle-btn', 'Show all', 'Show selected'); }
function toggleAwards() { toggleSection('award', 'award-toggle-btn', 'Show all', 'Show selected'); }
</script>

<div class="hero-header" markdown="1">

![]({{ '/assets/images/profile.png' | relative_url }}){: height="180px" width="182px"}

# Bokdol Lee

Student @ [International School for Elite Gifted Dogs](https://example.com/), Montmartre Hill No. 1

*Email*: bokdol at example dot edu\\
[<i class="ai ai-google-scholar-square fa-med"></i> Google Scholar](https://scholar.google.com/) &middot; [<i class="ai ai-cv-square fa-med"></i> CV](CV.pdf)

I am a Maltese from South Korea, currently enrolled at the International School for Elite Gifted Dogs on Montmartre Hill No. 1. With my three PhDs (Philosophy, Math, and Kinesiology), I take an interdisciplinary approach to the search for the perfect doggie life. Most of my best ideas arrive mid-nap.

**Research focus**: The purpose of life, the golden ratio of food/exercise/sleep, and the biomechanics of running and jumping.


</div>

<div class="section-header" markdown="1">

## Tech Reports

</div>

<!-- SYNC:TECH_REPORTS:BEGIN -->
- [Notes on Evaluating Squirrel Detectors in the Wild](https://example.com/blog/squirrel-detector-notes)\\
Bokdol Lee and Lab Members\\
Nov. 2025 | [Github](https://github.com/example/squirrel-detector-notes) | [Summary](https://example.com/thread-about-the-report)
- [A Minimal Harness for Reproducible Zoomie Benchmarks](https://arxiv.org/abs/0000.00003)\\
Kongi Park and Bokdol Lee\\
Apr. 2025
<!-- SYNC:TECH_REPORTS:END -->

<div class="section-header" markdown="1">

## Publications

<button id="pub-toggle-btn" class="pub-toggle-btn" onclick="togglePubs()">Show all</button>

</div>

<!-- SYNC:PUBLICATIONS:BEGIN -->
<div id="pub-selected" markdown="1">

### Selected Publications

- [Learning to Learn from Very Few Treats](https://arxiv.org/abs/0000.00001)\\
Mochi Choi, Kangwook Lee, Bokdol Lee, and Kongi Park\\
NeurIPS 2025 <span class="label-award">(oral)</span> | [Summary](https://example.com/thread-about-the-paper) | [Github](https://github.com/example/learning-from-treats)
- [A Simple Baseline That Is Surprisingly Hard to Fetch](https://arxiv.org/abs/0000.00002)\\
Bokdol Lee, Mochi Choi, Kangwook Lee, and Soyeon Choi\\
Arxiv 2025
- [The Golden Ratio of Food, Exercise, and Sleep: A Survey](https://example.com/journal-paper)\\
Bokdol Lee, Nabi Kim, and Prof. Sundae Kim\\
Transactions on Doggie Life Sciences, 2023


</div>

<div id="pub-full" style="display: none;" markdown="1">

### Preprints

- [A Simple Baseline That Is Surprisingly Hard to Fetch](https://arxiv.org/abs/0000.00002)\\
Bokdol Lee, Mochi Choi, Kangwook Lee, and Soyeon Choi\\
Arxiv 2025

### 2025

- [Learning to Learn from Very Few Treats](https://arxiv.org/abs/0000.00001)\\
Mochi Choi, Kangwook Lee, Bokdol Lee, and Kongi Park\\
NeurIPS 2025 <span class="label-award">(oral)</span> | [Summary](https://example.com/thread-about-the-paper) | [Github](https://github.com/example/learning-from-treats)

### 2024

- [On the Limits of Synthetic Kibble for Instruction Tuning](https://example.com/workshop-paper)\\
Kongi Park, Soyeon Choi, Mochi Choi, and Bokdol Lee\\
ICML 2024 Workshop on Good Behavior <span class="label-award">Best Paper Award</span>

### 2023

- [The Golden Ratio of Food, Exercise, and Sleep: A Survey](https://example.com/journal-paper)\\
Bokdol Lee, Nabi Kim, and Prof. Sundae Kim\\
Transactions on Doggie Life Sciences, 2023

### 2022

- A Non-Peer-Reviewed Abstract on Optimal Nap Scheduling\\
Bokdol Lee\\
Nap Theory Symposium (Abstract), 2022

### 2017 and earlier

- An Early Result From Puppyhood\\
Bokdol Lee and Prof. Sundae Kim\\
ISFT 2015


</div>
<!-- SYNC:PUBLICATIONS:END -->

<div class="section-header" markdown="1">

## Talks

<button id="talk-toggle-btn" class="pub-toggle-btn" onclick="toggleTalks()">Show all</button>

</div>

<!-- SYNC:TALKS:BEGIN -->
<div id="talk-selected" markdown="1">

### Selected Talks

- (Oct. 2025) Dogwood University Colloquium [(video)](https://example.com/talk-recording) [(slides)](https://example.com/talk-slides.pdf) — Why Do We Chase? Toward a Teleology of the Zoomies
- (May 2024) Workshop on Balanced Living, Squirrel State University — The Golden Ratio of Food, Exercise, and Sleep


</div>

<div id="talk-full" style="display: none;" markdown="1">

### All Talks

#### 2025
- (Oct. 2025) Dogwood University Colloquium [(video)](https://example.com/talk-recording) [(slides)](https://example.com/talk-slides.pdf) — *Why Do We Chase? Toward a Teleology of the Zoomies*


#### 2024
- (May 2024) Workshop on Balanced Living, Squirrel State University — *The Golden Ratio of Food, Exercise, and Sleep*
- (Nov. 2024) Panel on the Future of Treats, Dogwood Industry Summit


#### 2023
- (Feb. 2023) Movement Science Seminar, Maltese Institute of Technology — *Biomechanics of the Vertical Leap*


#### 2016 and earlier
- (Mar. 2015) Student Seminar, University of Barkeley — *An Early Talk From Puppy Kindergarten*



</div>
<!-- SYNC:TALKS:END -->

## Bokdol Lab @ International School for Elite Gifted Dogs
{: .people-list}

<!-- SYNC:PEOPLE:BEGIN -->
I am always looking for motivated students, postdocs, and collaborators with opposable thumbs — feel free to reach out.

- <img src="{{ '/assets/images/members/placeholder-1.png' | relative_url }}" class="member-icon"> [Mochi Choi](https://example.com/mochi), postdoc
- <img src="{{ '/assets/images/members/placeholder-2.png' | relative_url }}" class="member-icon"> [Kongi Park](https://example.com/kongi), PhD student (co-advised with [Prof. Sundae Kim](https://example.com/sundae))
- <img src="{{ '/assets/images/members/placeholder-9.png' | relative_url }}" class="member-icon"> Kangwook Lee, MS student
- <img src="{{ '/assets/images/members/placeholder-3.png' | relative_url }}" class="member-icon"> Ppoppi Yoon, undergraduate
- <img src="{{ '/assets/images/members/placeholder-10.png' | relative_url }}" class="member-icon"> Soyeon Choi, undergraduate (Snack Logistics Fellowship)
- <img src="{{ '/assets/images/members/placeholder-4.png' | relative_url }}" class="member-icon"> Coco Tanaka, visiting researcher (Maltese Institute of Technology)
- <img src="{{ '/assets/images/members/placeholder-5.png' | relative_url }}" class="member-icon"> Nabi Kim, furry collaborator (feline, adversarial reviewer)
- <img src="{{ '/assets/images/members/placeholder-6.png' | relative_url }}" class="member-icon"> [Dr. Baduk Jung](https://example.com/baduk), PhD (2024) => Research Scientist @ BigKibble
- <img src="{{ '/assets/images/members/placeholder-7.png' | relative_url }}" class="member-icon"> Sunji Han, MS (2023) => Fetch Engineer @ Zoomies Inc.
- <img src="{{ '/assets/images/members/placeholder-8.png' | relative_url }}" class="member-icon"> Dr. Kkomi Seo, postdoc (2020 -- 2022) => Assistant Professor @ Squirrel State University
-  Danbi Oh, undergraduate (Undergraduate Snack Research Fellowship) => PhD student @ University of Barkeley
-  Haetae Lim, visiting researcher (Overseas Dog Park University), 2023 => PhD student @ Overseas Dog Park University
<!-- SYNC:PEOPLE:END -->

## Awards & Service

<!-- SYNC:AWARDS:BEGIN -->
<div class="section-header" markdown="1">

### Awards and Honors

<button id="award-toggle-btn" class="pub-toggle-btn" onclick="toggleAwards()">Show all</button>

</div>

<div id="award-selected" markdown="1">

- Best Paper Award, [ICML 2024 Workshop on Good Behavior](https://example.com/workshop), 2024
- NSF (National Snack Foundation) CAREER Award, 2023

</div>

<div id="award-full" style="display: none;" markdown="1">

- Best Paper Award, [ICML 2024 Workshop on Good Behavior](https://example.com/workshop), 2024
- NSF (National Snack Foundation) CAREER Award, 2023
- Excellence in Fetch Award, Dogwood University, 2022
- Graduate Fellowship, National Snack Foundation, 2012 -- 2015

</div>

### Selected Services
- Area Chair, NeurIPS 2025, 2024, 2023
- Area Chair, ICML 2025, 2024
- Action Editor, Transactions on Doggie Life Research (TDLR), 2025, 2024
- Chief Napping Officer, Zoomies Inc., 2024 -- present
<!-- SYNC:AWARDS:END -->


## Teaching

<!-- SYNC:TEACHING:BEGIN -->
### At Dogwood University
- [PHIL 900 Advanced Topics in the Purpose of Life](https://example.com/phil900), Fall 2024
- KIN 500 Introduction to Fetch Mechanics, Spring 2024, Spring 2023.


### At University of Barkeley
- Teaching Assistant (Outstanding Teaching Assistant Award), MATH 200 Probability and Random Naps, Fall 2015.


<!-- SYNC:TEACHING:END -->


## Background

<!-- SYNC:BACKGROUND:BEGIN -->
### Academic Appointments
- Associate Professor, Dogwood University, 2024.07 -- 2025.06
- Assistant Professor, Dogwood University, 2018.08 -- 2024.06
- Postdoctoral Fellow, Institute for Advanced Napping, 2016.06 -- 2018.07<br>Mentor: Prof. Sundae Kim


### Education
- Student, International School for Elite Gifted Dogs, 2025.09 -- present (Elite Gifted Dog Studies)<br>Montmartre Hill No. 1
- Ph.D., National University of Fetch Sciences, 2013.08 -- 2016.05 (Kinesiology)<br>Advisor: Prof. Sundae Kim
- Ph.D., Maltese Institute of Technology, 2011.08 -- 2013.05 (Mathematics)<br>Thesis: The Golden Ratio, Revisited
- Ph.D., University of Barkeley, 2008.08 -- 2011.05 (Philosophy)<br>Thesis: On the Purpose of the Ball


### Work Experience
- Research Scientist (part-time), Bokdol & Co., 2022.01 -- present
- Treat Tasting Intern, Big Kibble Inc., 2013.06 -- 2013.09
<!-- SYNC:BACKGROUND:END -->
