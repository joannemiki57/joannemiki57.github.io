#!/usr/bin/env python3
"""Generate the static site from the content below.

Run from anywhere:  python3 _build/build.py
Edit the CONTENT section, re-run, and commit the generated .html files.
"""
import hashlib
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# =====================================================================
# CONTENT
# =====================================================================

SITE = {
    "first": "Joanne",
    "last": "Yun",
    "full": "Junghyun (Joanne) Yun",
    "email": "jyun45@wisc.edu",
    "scholar": "https://scholar.google.com/citations?user=6ZmnC-cAAAAJ&hl=en",
    "github": "https://github.com/joannemiki57",
    "linkedin": "https://www.linkedin.com/in/joannejyun/",
    "cv_pdf": "assets/pdf/Joanne_Yun_CV.pdf",
    "updated": "November 30, 2026",
    "url": "https://joannemiki57.github.io/",
}

ABOUT_HTML = """
<p class="phd-callout"><b>I'm applying to Ph.D. programs for Fall 2027!</b> I finish my M.S. in May 2027. <a href="cv/">CV</a> · <a href="mailto:jyun45@wisc.edu">email</a></p>

<p>I work on machine learning for manufacturing, mostly in-situ process monitoring with audio, video, and machine logs. Lately I'm hooked on <a href="projects/lpbf-acoustics/">sound</a>, and whether a microphone next to a machine can tell what is happening in the build, layer by layer.</p>

<p>I'm advised by <a href="https://engineering.wisc.edu/directory/profile/hantang-qin/">Prof. Hantang Qin</a> in the <a href="https://feap.wiscweb.wisc.edu/">FEAP Lab</a>. Before Madison I did my B.S. in Industrial Engineering at <a href="https://www.ajou.ac.kr/en/index.do">Ajou University</a> in Korea, first in my class, and this past summer I was at Purdue's LAMM.</p>

<p>I like to learn new stuff! Outside the lab I play violin (<a href="https://www.youtube.com/watch?v=-GKmjYU99sQ&amp;t=1438s">once on TV</a>), build Lego, and keep a long list of movies and books.</p>
"""

# (date, html). Newest first.
NEWS = [
    ("Nov 2026", 'Our perforation defect paper is under review at NAMRC 55, and an abstract on vision-language monitoring for micro- and nano-manufacturing was submitted to the IISE Annual Conference 2027. See <a href="publications/">publications</a>.'),
    ("Sep 2026", 'Leading the acoustic team on a DOE FIRE project, monitoring <a href="projects/lpbf-acoustics/">laser powder bed fusion builds with sound and video</a> to predict ductility and yield strength of each printed sample.'),
    ("Sep 2026", "Started my M.S. in Industrial &amp; Systems Engineering at UW–Madison, continuing in Prof. Hantang Qin's FEAP Lab. I'm also the reader and grader for ISyE 320 (Simulation and Probabilistic Modeling) this fall."),
    ("Oct 2026", "Toured the SHINE FLARE neutron irradiation facility with the DOE FIRE collaboration.",
     [("shine_flare.jpg", "At the SHINE FLARE facility with the FIRE collaboration")]),
    ("Sep 2026", "Went to the Quantum World Congress in Washington, D.C. with our NSF I-Corps Quantum+X team."),
    ("Aug 2026", "Presented our perforation defect detection work at UKC 2026, the US-Korea Conference on Science, Technology, and Entrepreneurship, in Orlando.",
     [("ukc2026.jpg", "UKC 2026 in Orlando")]),
    ("Sep 2026", "Co-Technical Lead for NSF I-Corps Quantum+X, interviewing people in the quantum industry about how quantum technology could support an LLM for fusion research."),
    ("Jun 2026", 'Our paper <a href="publications/">“Federated Learning-Based Regression Framework to Predict Printed Line Width in Electrohydrodynamic Inkjet Printing”</a> was presented at NAMRC 54 (MSEC 2026) at Penn State and published in <i>Manufacturing Letters</i>. I went with the Purdue LAMM group!',
     [("msec2026.jpg", "With the Purdue LAMM group at MSEC 2026")]),
    ("Jun 2026", 'Our perforation defect detection poster won 2nd Place at the IEOM Senior Capstone Design Competition in Milwaukee.'),
    ("Jun 2026", 'Started a summer research internship at Purdue LAMM with Prof. Martin Jun, working on <a href="projects/ded-acoustics/">acoustic monitoring for directed energy deposition</a> and <a href="projects/svm-calibration/">surround-view camera calibration</a>. I also led Python labs for the KIAT Data Analytics Program.'),
    ("Jun 2026", "Co-Entrepreneurial Lead for NSF I-Corps BOOST, interviewing people in nuclear operations about how they manage knowledge."),
    ("May 2026", "Our team placed 3rd of 33 teams in the IISE QCRE Data Challenge."),
    ("Mar 2026", "Went to the KSEA Midwest Regional Conference in Chicago."),
    ("Apr 2026", "Presented my research proposal on federated learning for bandwidth-constrained remaining-useful-life prediction, from an independent study with Prof. Kaibo Liu (Jan–May 2026)."),
    ("Apr 2026", '<a href="https://github.com/joannemiki57/IncidentCopilot">Incident Copilot</a> won 1st Place at the UW–Madison LikeLion Hackathon, and <a href="https://github.com/joannemiki57/Polaris">Polaris</a> was a finalist at the UW–Madison Cursor Hackathon.'),
    ("Apr 2026", "Presented OraQ, an AI oral cancer pre-screening app, with the LikeLion Data Science Team. I built the data pipeline and the backend."),
    ("Sep 2025", "Came to UW–Madison as a visiting student in Industrial &amp; Systems Engineering and joined Prof. Hantang Qin's FEAP Lab. Our team took 4th Place in the Plexus Challenge at the Engineering Makerthon."),
    ("May 2025", "Presented “Bicycle Lift Installation Optimization based on Spatial Information” at the Korean Society of Systems Engineering."),
    ("Nov 2024", "Our microfluidic sweat-sensing patch won 2nd Place in the MOTIR field-based technical problem-solving project.",
     [("motir_award.jpg", "Award ceremony for the 2024 field-based technical problem-solving project"), ("sweat_patch.jpg", "The microfluidic sweat patch")]),
    ("May 2024", "Received the Department Chair's Award for top grades among first-year Industrial Engineering students at Ajou.",
     [("dept_award.jpg", "Department Chair's Award, Ajou University")]),
]

ME = ["J. Yun", "Junghyun Yun", "Joanne Yun"]

PUBS = [
    {
        "key": "yun2027lpbf",
        "year": "In preparation",
        "abbr": "Manuscript",
        "abbr_class": "soft",
        "thumb": "assets/img/projects/lpbf_spectrogram.jpg",
        "title": "Material-Aware Acoustic Monitoring for Density Prediction in Laser Powder Bed Fusion",
        "authors": ["Joanne Yun", "Hasnaa Ouidadi", "Z. D'Amico", "A. Wadhwa", "Hantang Qin"],
        "venue": "",
        "date": "",
        "award": "",
        "abstract": "",
        "links": [("Project", "projects/lpbf-acoustics/")],
        "bibtex": "",
        "selected": False,
    },
    {
        "key": "ouidadi2027perforation",
        "year": "Submitted",
        "abbr": "NAMRC 55",
        "abbr_class": "soft",
        "thumb": "assets/img/projects/defect_classes.jpg",
        "title": "Deep Learning-Based Perforation Defect Detection and Classification for Automated Industrial Inspection: An Industry Case Study",
        "authors": ["Hasnaa Ouidadi", "Joanne Yun", "Khawlah Alharbi", "Pengyu Zhang", "Hantang Qin"],
        "venue": "<em>55th SME North American Manufacturing Research Conference (NAMRC 55)</em>",
        "date": "2027",
        "award": "",
        "abstract": "",
        "links": [("Project", "projects/perforation-defects/")],
        "bibtex": "",
        "selected": False,
    },
    {
        "key": "zhang2027vlm",
        "year": "Submitted",
        "abbr": "IISE 2027",
        "abbr_class": "soft",
        "thumb": "",
        "title": "An Online Vision-Language Monitoring and Advisory System for Micro- and Nano-Manufacturing",
        "authors": ["Pengyu Zhang", "Hasnaa Ouidadi", "Joanne Yun", "Hantang Qin"],
        "venue": "Abstract submitted, <em>IISE Annual Conference</em>",
        "date": "2027",
        "award": "",
        "abstract": "",
        "links": [],
        "bibtex": "",
        "selected": False,
    },
    {
        "key": "zhang2026federated",
        "year": "2026",
        "abbr": "Mfg. Letters",
        "thumb": "assets/img/projects/ehd_fl.jpg",
        "title": "Federated Learning-Based Regression Framework to Predict Printed Line Width in Electrohydrodynamic Inkjet Printing",
        "authors": ["Pengyu Zhang", "Junghyun Yun", "Hantang Qin"],
        "venue": "<em>Manufacturing Letters</em>, vol. 49, pp. 1298–1307. 54th SME North American Manufacturing Research Conference (NAMRC 54)",
        "date": "2026",
        "award": "",
        "abstract": "Accurate prediction of printed line width is essential to achieve dimensional precision and process stability in electrohydrodynamic (EHD) printing. However, training a reliable regression model requires large, diverse datasets that capture the full spectrum of process variability. In practice, data generated from different EHD systems or laboratories often exhibit domain-specific characteristics due to differences in environmental factors such as humidity, temperature, and equipment condition. These discrepancies, coupled with data privacy and ownership constraints, hinder the creation of centralized datasets for model development. To address this challenge, this study introduces a federated learning (FL)-based regression framework that enables collaborative model training across distributed EHD systems without exposing raw data. Each client trains a local regressor using its own process and imaging data, and a global model is periodically aggregated to integrate distributed knowledge while preserving confidentiality. Experimental results demonstrate that the developed FL framework effectively captures inter-system variability and achieves superior prediction accuracy compared with individual learning. Furthermore, transfer learning experiments confirm the framework's scalability to new inks and substrates. This work establishes a foundation for privacy-preserving, generalizable, and data-driven control in next-generation additive manufacturing systems.",
        "links": [
            ("DOI", "https://doi.org/10.1016/j.mfglet.2026.08.036"),
            ("Project", "projects/ehd-federated/"),
        ],
        "bibtex": """@article{zhang2026federated,
  title   = {Federated Learning-Based Regression Framework to Predict Printed Line Width in Electrohydrodynamic Inkjet Printing},
  author  = {Zhang, Pengyu and Yun, Junghyun and Qin, Hantang},
  journal = {Manufacturing Letters},
  volume  = {49},
  pages   = {1298--1307},
  year    = {2026},
  doi     = {10.1016/j.mfglet.2026.08.036}
}""",
        "selected": True,
    },
    {
        "key": "yun2026ieom",
        "year": "2026",
        "abbr": "IEOM 2026",
        "abbr_class": "alt",
        "thumb": "assets/img/projects/defect_poster.jpg",
        "title": "End-to-End Computer Vision Pipeline for Perforation Defect Detection and Classification in Industrial Imaging",
        "authors": ["Joanne Yun", "Hasnaa Ouidadi", "Khawlah Alharbi", "Pengyu Zhang", "Hantang Qin"],
        "venue": "In <em>Proceedings of the 11th North American Conference on Industrial Engineering and Operations Management</em>, Milwaukee, WI",
        "date": "Jun 2026",
        "award": "2nd Place, IEOM Senior Capstone Design Competition",
        "abstract": "",
        "links": [
            ("Paper", "https://index.ieomsociety.org/index.cfm/item/64561"),
            ("Poster", "assets/pdf/IEOM2026_poster_Yun.pdf"),
            ("Project", "projects/perforation-defects/"),
        ],
        "bibtex": "",
        "selected": True,
    },
    {
        "key": "yun2025bicycle",
        "year": "2025",
        "abbr": "KSSE 2025",
        "abbr_class": "soft",
        "thumb": "",
        "title": "Bicycle Lift Installation Optimization based on Spatial Information",
        "authors": ["Joanne Yun"],
        "venue": "Talk, <em>The Korean Society of Systems Engineering</em>, Korea",
        "date": "May 2025",
        "award": "",
        "abstract": "",
        "links": [],
        "bibtex": "",
        "selected": False,
    },
]

# Research projects: these get their own pages.
RESEARCH = [
    {
        "slug": "lpbf-acoustics",
        "title": "Listening to a Laser Powder Bed Fusion Print",
        "sub": "UW–Madison FEAP Lab · Sep 2026 – present",
        "img": "assets/img/projects/lpbf_plate.jpg",
        "blurb": "Can a microphone tell how strong each printed part will be? Step one was splitting a 5-hour build recording into 209 layers automatically.",
        "tags": ["acoustics", "video", "signal processing", "LPBF"],
        "meta": "DOE FIRE project · Team lead, acoustic team",
        "body": """
<p>In laser powder bed fusion (LPBF), a recoater spreads powder and a laser melts each layer, and a microphone and a camera in the chamber record all of it. For a DOE FIRE project on EUROFER97 steel, we want to predict the <b>ductility and yield strength</b> of each printed sample from those recordings. On a multi-hour build, cutting the audio into layers and locating every sample both have to be automatic before any modeling starts.</p>

<div class="figure"><img src="../../assets/img/projects/lpbf_spectrogram.jpg" alt="Spectrogram of LPBF chamber audio for one layer"><figcaption>Chamber microphone spectrogram for a single layer, after cleaning.</figcaption></div>

<p>RMS and watchdog methods, the obvious first tries, found 415 to 3,039 layer boundaries on a build that has 209. Template matching on the recoater sound, after acoustic equalization, found all 209.</p>

<h3>What else I built</h3>
<ul>
<li>Built a laser-off detector for the chamber video that finds 95 laser-off intervals in about 620,000 frames, in roughly 2.5 minutes on a laptop. It gives an independent check on the audio timeline.</li>
<li>Mapped the build plate with a homography so each sound can be tied to the sample being printed. It recovers 331 of the 353 sample positions in the camera frames.</li>
<li>Packaged the audio and video sync into a tool, and used it to cut the build audio into clips for 151 samples.</li>
<li>Ran the first baselines. Acoustic features recover laser power at R² 0.96–0.97. For density, going from sound to process parameters and then to density reaches R² 0.63, against 0.33 from sound alone.</li>
</ul>

<div class="figure"><img src="../../assets/img/projects/lpbf_template.jpg" alt="Equalized spectrogram of the recoater template"><figcaption>The recoater pass has a clear acoustic signature, which becomes a template for matching.</figcaption></div>

<div class="fig-row">
<div class="figure"><img src="../../assets/img/projects/lpbf_roi.jpg" alt="Camera frame with detected scan positions"><figcaption>Camera frame with the build-plate region and detected part positions.</figcaption></div>
<div class="figure"><img src="../../assets/img/projects/lpbf_layermap.jpg" alt="Numbered part map for layer 58"><figcaption>Part-by-part scan order mapped for one layer.</figcaption></div>
</div>

<div class="figure"><img src="../../assets/img/projects/lpbf_recoat.jpg" alt="Sequence of video frames during recoating"><figcaption>Video frames across a recoat, used to line the audio up with what the machine is doing.</figcaption></div>
""",
    },
    {
        "slug": "ded-acoustics",
        "title": "Acoustic Process Monitoring in Directed Energy Deposition",
        "sub": "Purdue LAMM · Summer 2026",
        "img": "assets/img/projects/ded_machine.jpg",
        "blurb": "A 7–8.5 kHz burst that shows up only when the laser is on, found by syncing audio, video, and machine logs.",
        "tags": ["acoustics", "DED", "synchronization"],
        "meta": "Laboratory for Advanced Multiscale Manufacturing · Prof. Martin Jun · Research intern",
        "body": """
<p>A directed energy deposition (DED) machine is loud, and most of that noise has nothing to do with the melt pool. So the first job was to work out which subsystem makes which sound.</p>

<div class="figure"><img src="../../assets/img/projects/ded_machine.jpg" alt="DED deposition head inside the chamber"><figcaption>The deposition head, filmed through the chamber window during a run.</figcaption></div>

<div class="figure"><img src="../../assets/img/projects/ded_spectrogram.jpg" alt="Spectrogram of a DED run against program time"><figcaption>Spectrogram of a DED run (0–8 kHz) against machine program time.</figcaption></div>

<h3>What I did</h3>
<ul>
<li>Analyzed a six-run isolation experiment in which powder feed, stage motion, and laser were switched on independently.</li>
<li>Synchronized audio, video, and machine logs by regressing the panel O<sub>2</sub> readings against the log, with a 0.17 s residual. This corrected an earlier manual offset estimate by 3.4 s.</li>
<li>Mapped G-code operations to machine-log timestamps and segmented the audio into contour, infill, traverse, and layer transition, so laser-on and laser-off runs of the same operation could be compared directly.</li>
<li>Showed that the laser cannot be detected from band energy alone (under 0.4 dB difference). Averaging over 45 laser-on edges then recovered a <b>7–8.5 kHz burst</b> at about 6σ that is absent from the laser-off control. It may be a signature of the laser itself.</li>
</ul>

<div class="figure"><img src="../../assets/img/projects/ded_timefreq.jpg" alt="Waveform and spectrogram of a synchronized run"><figcaption>Waveform and spectrogram of one synchronized run.</figcaption></div>
""",
    },
    {
        "slug": "svm-calibration",
        "title": "Geometry-Based Surround-View Camera Calibration",
        "sub": "Purdue LAMM · Summer 2026",
        "img": "assets/img/projects/calib_grid.jpg",
        "blurb": "Calibrating truck fisheye cameras with no printed targets, using the vehicle's own body edge. Median roll error under 1.7°.",
        "tags": ["computer vision", "calibration", "OpenCV", "C++"],
        "meta": "Laboratory for Advanced Multiscale Manufacturing · Prof. Martin Jun · with Miratek and Hyundai Translead",
        "body": """
<p>Surround-view systems stitch four fisheye cameras into a single bird's-eye view. If one camera is slightly rotated, the seams tear. Factory calibration uses printed targets. The goal here was to calibrate without them, so a truck or bus can keep itself calibrated after it leaves the factory.</p>

<div class="figure"><img src="../../assets/img/projects/calib_grid.jpg" alt="Four fisheye views with projected ground grids"><figcaption>Projected ground grids on all four fisheye cameras, used to check the extrinsics.</figcaption></div>

<h3>What I did</h3>
<ul>
<li>Proposed a target-free extrinsic calibration method that uses the vehicle body boundary as a geometric constraint, estimating roll and then yaw with gradient-based boundary detection and Huber-loss optimization.</li>
<li>Reached a <b>median roll error of 1.21–1.68°</b> across 232 camera views from 58 real bus images, and cut the worst-case error from 26.8° to 19.2° compared with the existing method, measured in a C++/OpenCV evaluation harness.</li>
<li>Traced about half of the remaining error to a per-camera systematic bias, and found a simulator update that had silently corrupted the ground truth for 56 of 58 sessions.</li>
</ul>

<div class="fig-row">
<div class="figure"><img src="../../assets/img/projects/calib_ground.jpg" alt="Usable ground regions per camera"><figcaption>Which parts of each view are usable road surface.</figcaption></div>
<div class="figure"><img src="../../assets/img/projects/calib_sim.jpg" alt="Simulated fisheye front view"><figcaption>A simulated fisheye front view from the surround-view simulator.</figcaption></div>
</div>
""",
    },
    {
        "slug": "ehd-federated",
        "title": "Federated Learning for EHD Inkjet Printing",
        "sub": "UW–Madison FEAP Lab · 2025–2026 · Manufacturing Letters",
        "img": "assets/img/projects/ehd_fl.jpg",
        "blurb": "A model with R² 0.983 on its own printer goes negative on someone else's. Federated learning narrows that gap without pooling data.",
        "tags": ["federated learning", "XGBoost", "additive manufacturing"],
        "meta": "with Pengyu Zhang and Prof. Hantang Qin · <a href=\"https://doi.org/10.1016/j.mfglet.2026.08.036\">Paper (DOI)</a>",
        "body": """
<p>Electrohydrodynamic (EHD) inkjet printing uses an electric field to pull very fine lines of ink out of a nozzle. How wide the line comes out depends on voltage, frequency, duty ratio, standoff distance, and on the particular machine and room. Each lab has its own data and usually can't share it. Federated learning lets every lab train locally and share only model updates.</p>

<div class="fig-row">
<div class="figure"><img src="../../assets/img/projects/ehd_setup.jpg" alt="EHD printing setup schematic"><figcaption>EHD printing setup and how frequency changes line width.</figcaption></div>
<div class="figure"><img src="../../assets/img/projects/ehd_fl.jpg" alt="Federated learning server and clients diagram"><figcaption>Each printing system is a client, and only model parameters go to the server.</figcaption></div>
</div>

<h3>My part</h3>
<ul>
<li>Built the per-client XGBoost baselines for 8 printing systems (1,185 runs), the models the federated framework is compared against.</li>
<li>Showed that the best single-client model (R² 0.983 on its own data) went <b>negative</b> on four of the eight clients.</li>
<li>Traced the failure to non-IID client data (different substrates, printers, operators, and available features) and built the pandas ETL pipeline that made the client datasets comparable.</li>
</ul>

<div class="figure"><img src="../../assets/img/projects/ehd_scatter.jpg" alt="Actual vs predicted line width for individual, centralized, and federated learning"><figcaption>Actual vs. predicted line width for individual, centralized, and federated learning. Figure from Zhang, Yun &amp; Qin, <i>Manufacturing Letters</i> 49 (2026), CC BY-NC-ND 4.0.</figcaption></div>
""",
    },
    {
        "slug": "perforation-defects",
        "title": "Perforation Defect Detection for Industrial Inspection",
        "sub": "UW–Madison FEAP Lab · 2025–2026",
        "img": "assets/img/projects/defect_classes.jpg",
        "blurb": "We labeled 900 of 25,000 images instead of all of them.",
        "tags": ["object detection", "pseudo-labeling", "Faster R-CNN"],
        "meta": "Co-led with postdoctoral researcher Hasnaa Ouidadi · Prof. Hantang Qin",
        "body": """
<p>An industry partner had about 25,000 unlabeled images of perforated material and needed defects found and classified automatically. Hand-labeling all of them was not an option, so most of the work went into deciding which images to label and how to label the rest automatically.</p>

<div class="figure"><img src="../../assets/img/projects/defect_poster.jpg" alt="IEOM 2026 poster"><figcaption>Our poster at IEOM 2026 in Milwaukee, which won 2nd Place in the Senior Capstone Design Competition. <a href="../../assets/pdf/IEOM2026_poster_Yun.pdf">PDF</a></figcaption></div>

<h3>What I did</h3>
<ul>
<li>Designed the sampling strategy that picked roughly 900 images (informative plus random) out of 25,000 for labeling.</li>
<li>Co-wrote the sampling and pseudo-labeling methods for the manuscript, and evaluated the adaptive-thresholding pseudo-labeler with component ablations and a six-parameter sensitivity analysis.</li>
<li>Under a center-based localization metric, the pseudo-labeler located <b>93.4% of 852 regions</b> across 213 images with 18 false boxes, and stayed at 92–95% across every sensitivity setting.</li>
<li>Designed that center-based metric after finding that over-padded ground-truth boxes made IoU@0.5 penalize detections that were actually correct.</li>
<li>Trained a Faster R-CNN detector (AP50 96.8%).</li>
</ul>

<div class="figure"><img src="../../assets/img/projects/defect_classes.jpg" alt="Four perforation region classes"><figcaption>The four region classes: (a) non-defective, (b) missing, (c) touching, (d) out-of-bounds.</figcaption></div>
""",
    },
]

# Smaller projects: grid cards, no page of their own.
BUILDS = [
    {"title": "RTOS (Real to Sim)", "icon": "fa-solid fa-robot", "sub": "Co-founder &amp; COO · startup · Oct 2026 – present",
     "text": "One video of a factory floor becomes a digital twin where robots can be tested before anyone buys them.",
     "tags": ["CP-SAT", "MILP", "SimPy"], "url": "https://www.rltosim.com/"},
    {"title": "Enveda CASMI 2026", "icon": "fa-solid fa-flask", "sub": "Kaggle competition · Sep 2026 – present",
     "text": "Naming a molecule from its mass spectrum alone, in a Kaggle field of 5,300+ teams.",
     "tags": ["LightGBM", "ranking", "PyTorch"], "url": ""},
    {"title": "Incident Copilot", "img": "assets/img/projects/build_incident.jpg", "icon": "fa-solid fa-life-ring", "sub": "1st Place · UW–Madison LikeLion Hackathon 2026",
     "text": "Raw server logs in, an action plan out, and a person approves every step. Built in one day.",
     "tags": ["Next.js", "FastAPI", "SSE"], "url": "https://github.com/joannemiki57/IncidentCopilot"},
    {"title": "Polaris", "img": "assets/img/projects/build_polaris.jpg", "icon": "fa-solid fa-diagram-project", "sub": "Finalist · UW–Madison Cursor Hackathon 2026",
     "text": "Type a research question and get a knowledge graph built from real papers, then chat with them.",
     "tags": ["React", "TypeScript", "Gemini"], "url": "https://github.com/joannemiki57/Polaris"},
    {"title": "OraQ", "icon": "fa-solid fa-tooth", "sub": "LikeLion Data Science Team · Spring 2026",
     "text": "One photo of the inside of your mouth gives an oral cancer risk score. I built the dataset and the backend.",
     "tags": ["backend", "CNN", "mobile"], "url": ""},
    {"title": "PCB Defect Detector", "icon": "fa-solid fa-microchip", "sub": "4th Place · Plexus Challenge, UW–Madison Engineering Makerthon 2025",
     "text": "No defect photos needed. It learns what each part should look like and flags anything that doesn't match.",
     "tags": ["Raspberry Pi", "computer vision"], "url": "https://engineering.wisc.edu/news/hackathon-makerthon-brings-students-together-to-solve-industry-challenges/"},
    {"title": "Solar Panel Anomaly Detection", "icon": "fa-solid fa-solar-panel", "sub": "Ajou University · with Korea Midland Power &amp; Kernelog",
     "text": "Spotting failing solar panels from their telemetry, for a power company's digital twin.",
     "tags": ["digital twin", "anomaly detection"], "url": ""},
    {"title": "Microfluidic Sweat Patch", "icon": "fa-solid fa-droplet", "sub": "2nd Place · MOTIR field-based problem-solving project 2024 · team lead",
     "text": "A skin patch that changes color with sweat pH, and an image algorithm that reads the number off it.",
     "tags": ["microfluidics", "image analysis"], "url": ""},
    {"title": "Virtual Aircraft Assembly", "icon": "fa-solid fa-plane", "sub": "Ajou University · 2025",
     "text": "Take a jet engine apart and put it back together in 3D. Built in Unity.",
     "tags": ["Unity", "C#"], "url": ""},
    {"title": "Bicycle Lift Installation Optimization", "icon": "fa-solid fa-map-location-dot", "sub": "Korean Society of Systems Engineering · 2025",
     "text": "Finding the steep roads where a city's bicycle lifts would help the most, from public map data.",
     "tags": ["QGIS", "optimization"], "url": ""},
    {"title": "Trips", "img": "assets/img/projects/build_trips.jpg", "icon": "fa-solid fa-images", "sub": "Personal project · iOS",
     "text": "Turns a trip's camera roll into a finished album once you're home.",
     "tags": ["Swift", "SwiftUI"], "url": "https://github.com/joannemiki57/Trips"},
]

# Life graph on the about page. Height = how much I was enjoying and growing in learning (my own scale, 0–10).
# College levels rise by a constant ratio per point (1.5 -> 9.4), so the last two years read as exponential.
# kind: "m" milestone, "t" plot twist, "u" turning point, "n" next.
# (sort date, kind, date label, place, title, text, level)
JOURNEY = [
    (2004.0, 'm', '2004', 'Vancouver, Canada', 'Born in Vancouver, Canada',
     '', 2.6),
    (2009.0, 'm', 'Age 5', 'Korea', 'Gifted-education program',
     'I joined a gifted-education program in Korea when I was five.', 3.4),
    (2012.2, 'm', '2012', 'Los Angeles, CA', 'Violin, UCLA honor orchestra',
     'I played in the front row of the violin section, and I was on TV!', 4.2),
    (2013.08, 'm', 'Jan 2013', 'Seoul, Korea', 'Silver, national math assessment',
     'I won silver in the grade 2 math division of a national English and math test.', 4.0),
    (2013.9, 'm', 'Nov 2013', 'Seoul, Korea', 'Gold, National Creative Mathematics Competition',
     '', 4.6),
    (2014.6, 'm', '2014', 'China', 'Gold, International Youth Mathematics Invitation',
     'This was part of the Shiing-Shen Chern Mathematics Week in China.', 5.0),
    (2018.3, 't', 'Middle school', 'Seoul, Korea', 'Korean Mathematical Olympiad',
     "I prepared for the KMO, but it didn't work out.", 3.0),
    (2019.4, 't', 'Middle school', 'Seoul, Korea', 'Gave up on a gifted science high school',
     '', 2.1),
    (2021.0, 't', 'High school', 'Daechi-dong, Seoul', 'Cram-school years in Daechi-dong',
     'I studied hard but lost sight of why I was studying.', 1.2),
    (2022.87, 'u', 'Nov 2022', 'Seoul, Korea', 'Turning point',
     'After the college entrance exam, I started thinking about what I really wanted to do.', 0.7),
    (2023.17, 'm', 'Mar 2023', 'Suwon, Korea', 'B.S. in Industrial Engineering, Ajou University',
     "I joined Prof. Jooyeon Lee's lab.", 1.5),
    (2023.6, 'm', 'Aug 2023', 'Suwon, Korea', '1st Place, Ajou Hidden Champion Contest',
     '', 1.71),
    (2024.85, 'm', 'Nov 2024', 'Suwon, Korea', '2nd Place, MOTIR field problem-solving project',
     'I led our team in building a microfluidic patch that reads sweat pH.', 1.95),
    (2025.35, 'm', 'May 2025', 'Korea', 'First conference talk, KSSE',
     'I presented a study on where to place bicycle lifts using spatial data.', 2.22),
    (2025.7, 'm', 'Sep 2025', 'Madison, WI', 'Joined FEAP Lab, UW–Madison',
     'I came to UW–Madison as a visiting student and started working with Prof. Hantang Qin.', 2.53),
    (2026.0, 'm', 'Jan 2026', 'Madison, WI', 'Independent study with Prof. Kaibo Liu',
     'I worked on federated learning for remaining-useful-life prediction.', 2.89),
    (2026.25, 'm', 'Apr 2026', 'Madison, WI', '1st Place, UW–Madison LikeLion Hackathon',
     'Our team built Incident Copilot, an AI incident-response tool, in one day.', 3.29),
    (2026.35, 'm', 'May 2026', 'Madison, WI', '3rd of 33, IISE QCRE Data Challenge',
     'Competed with my lab teammates during my first year at UW–Madison.', 3.75),
    (2026.42, 'm', 'Jun 2026', 'Milwaukee, WI', 'First papers at NAMRC 54 and IEOM',
     'Our poster won 2nd Place at the IEOM capstone competition.', 4.28),
    (2026.45, 'm', 'Jun 2026', 'West Lafayette, IN', 'Research internship at Purdue',
     'I started a summer research internship at Purdue with Prof. Martin Jun.', 4.62),
    (2026.5, 't', 'Summer 2026', 'West Lafayette, IN', 'The laser didn\'t show up in band energy',
     'I found a 7–8.5 kHz burst that shows up when the laser turns on and not in the laser-off run.', 4.25),
    (2026.6, 'm', 'Aug 2026', 'Madison, WI', 'B.S., ranked 1st of 139',
     '', 5.56),
    (2026.68, 'm', 'Sep 2026', 'Madison, WI', 'Started M.S. and led the FIRE acoustic team',
     'We monitor laser powder bed fusion builds with audio and video for a DOE project.', 6.34),
    (2026.76, 't', 'Oct 2026', 'Madison, WI', 'Hundreds of false layer boundaries',
     'Earlier methods found 415 to 3,039 boundaries. Template matching on the recoater sound found the correct 209 layers.', 6.0),
    (2026.79, 'm', 'Oct 2026', 'Madison, WI', 'Co-founded RTOS',
     'A 4-person startup that turns one site video into a robot-ready digital twin for pre-deployment testing.', 6.9),
    (2026.82, 't', 'Fall 2026', 'Madison, WI', 'Sound alone wasn\'t enough for density',
     'An acoustic-only density model reached R² 0.33. Adding process parameters as a middle step raised it to R² 0.63.', 6.6),
    (2026.88, 'm', 'Nov 2026', 'Madison, WI', 'NAMRC 55 and IISE 2027 submissions',
     "I'm applying to Ph.D. programs for Fall 2027.", 9.4),
    (2027.67, 'n', 'Fall 2027', '?', 'Ph.D., Fall 2027',
     '', 14.0),
]

JOURNEY_LINKS = {
    "Violin, UCLA honor orchestra": ("Watch the video", "https://www.youtube.com/watch?v=-GKmjYU99sQ&t=1438s"),
    "3rd of 33, IISE QCRE Data Challenge": ("See the LinkedIn post", "https://www.linkedin.com/feed/update/urn:li:share:7450645378946846720/"),
    "Co-founded RTOS": ("Visit the website", "https://www.rltosim.com/"),
}
STAGES = [("Childhood", "Childhood"), ("Middle–High School", "School"), ("B.S.", "B.S."), ("M.S.", "M.S.")]


def _hermite_path(xs, ys):
    """Monotone cubic (Fritsch–Carlson) through the points; returns an SVG path."""
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
            continue
        a, b = m[i] / d[i], m[i + 1] / d[i]
        s = a * a + b * b
        if s > 9:
            t = 3 / s ** 0.5
            m[i], m[i + 1] = t * a * d[i], t * b * d[i]
    path = [f"M{xs[0]:.1f},{ys[0]:.1f}"]
    for i in range(n - 1):
        h = xs[i + 1] - xs[i]
        path.append(f"C{xs[i] + h / 3:.1f},{ys[i] + m[i] * h / 3:.1f} {xs[i + 1] - h / 3:.1f},{ys[i + 1] - m[i + 1] * h / 3:.1f} {xs[i + 1]:.1f},{ys[i + 1]:.1f}")
    return " ".join(path)


def journey_html():
    W, H = 800, 256
    X0, X1 = 24, 776
    Y0, Y1 = 206, 18                   # baseline and top
    TOP = 10.5                         # levels above this are clipped to the top (the ? point)
    n = len(JOURNEY)
    fx = lambda i: X0 + i * (X1 - X0) / (n - 1)          # evenly spaced, so busy years stay readable
    fy = lambda lv: Y0 - min(lv, TOP) / TOP * (Y0 - Y1)

    solid = [k for k, j in enumerate(JOURNEY) if j[1] != "n"]
    xs = [fx(k) for k in solid]
    ys = [fy(JOURNEY[k][6]) for k in solid]
    path = _hermite_path(xs, ys)
    now = solid[-1]
    turn = next(k for k, j in enumerate(JOURNEY) if j[1] == "u")
    nx, ny = fx(n - 1), fy(JOURNEY[-1][6])

    pts, data = [], []
    for k, (t, kind, dlab, place, title, text, lv) in enumerate(JOURNEY):
        x, y = fx(k), fy(lv)
        hot = k in (turn, now)
        if kind == "n":
            mark = f'<text class="jg-q" x="{x:.1f}" y="{y + 5:.1f}">?</text>'
        else:
            mark = f'<circle class="jg-dot{" jg-hot" if hot else ""}" cx="{x:.1f}" cy="{y:.1f}" r="{5 if hot else 2.6}"/>'
        pts.append(f'<g class="jg-pt" data-i="{k}" tabindex="-1" aria-label="{esc(dlab + ": " + title)}">'
                   f'<circle class="jg-hit" cx="{x:.1f}" cy="{y:.1f}" r="12"/>{mark}</g>')
        link = JOURNEY_LINKS.get(title)
        data.append({"date": dlab, "place": place, "title": title, "text": text,
                     "link": link[1] if link else "", "linkLabel": link[0] if link else ""})

    labels = (f'<text class="jg-note" x="{fx(turn):.1f}" y="{fy(JOURNEY[turn][6]) + 24:.1f}">Turning point</text>'
              f'<text class="jg-note" x="{fx(now) - 12:.1f}" y="{fy(JOURNEY[now][6]) - 8:.1f}" text-anchor="end">Now</text>')
    # Life stages, drawn as quiet dividers with names under the axis.
    def stage(t):
        return 0 if t < 2017 else 1 if t < 2023 else 2 if t < 2026.65 else 3
    st = [stage(j[0]) for j in JOURNEY]
    cuts = [k for k in range(1, n) if st[k] != st[k - 1]]
    edges = [X0] + [(fx(k - 1) + fx(k)) / 2 for k in cuts] + [X1]
    stages = []
    for e in edges[1:-1]:
        stages.append(f'<line class="jg-split" x1="{e:.1f}" x2="{e:.1f}" y1="{Y1 - 6}" y2="{Y0 + 16}"/>')
    for (lo, hi), (long, short) in zip(zip(edges, edges[1:]), STAGES):
        mid = (lo + hi) / 2
        stages.append(f'<text class="jg-stage" x="{mid:.1f}" y="{Y0 + 34}"><tspan class="jg-long">{long}</tspan><tspan class="jg-short">{short}</tspan></text>')
    svg = f"""<svg class="jg-svg" viewBox="0 0 {W} {H}" role="group" aria-label="Life graph, 2004 to 2027">
<line class="jg-axis" x1="{X0}" x2="{X1}" y1="{Y0 + 10}" y2="{Y0 + 10}"/>
<path class="jg-line" d="{path}"/>
<path class="jg-future" d="M{xs[-1]:.1f},{ys[-1]:.1f} Q{nx - 4:.1f},{ys[-1]:.1f} {nx:.1f},{ny + 8:.1f}"/>
{labels}
{''.join(stages)}
{''.join(pts)}
</svg>"""
    return f"""<div class="journey" data-start="{now}">
{svg}
<div class="jg-card" aria-live="polite">
<div class="jg-meta"><span class="jg-date"></span></div>
<h3 class="jg-title"></h3>
<p class="jg-text"></p>
<a class="jg-link" href="#" target="_blank" rel="noopener" hidden><i class="fa-brands fa-youtube"></i> <span></span></a>
<div class="jg-nav"><button class="jg-prev" aria-label="Previous point"><i class="fa-solid fa-arrow-left"></i></button><button class="jg-next-btn" aria-label="Next point"><i class="fa-solid fa-arrow-right"></i></button><span class="jg-count"></span></div>
</div>
<script type="application/json" class="jg-data">{json.dumps(data, ensure_ascii=False)}</script>
</div>"""


# Movies: the ones I reviewed well first, then my all-time favorites, then my other top ratings.
# (imdb id, title, year, my rating out of 5 or "", favorite?, IMDb poster id or a full poster URL for the English release)
MOVIES = [
    ("tt6710474", "Everything Everywhere All at Once", 2022, "5.0", False, "MV5BOWNmMzAzZmQtNDQ1NC00Nzk5LTkyMmUtNGI2N2NkOWM4MzEyXkEyXkFqcGc@"),
    ("tt1683526", "Detachment", 2011, "5.0", True, "MV5BMTM3NzQzMDA5Ml5BMl5BanBnXkFtZTcwODA5NTcyNw@@"),
    ("tt23736044", "Monster", 2023, "4.5", False, "https://a.ltrbxd.com/resized/film-poster/9/4/7/0/3/0/947030-monster-0-600-0-900-crop.jpg?v=9787f75532"),
    ("tt17009710", "Anatomy of a Fall", 2023, "4.0", False, "MV5BYTk3MjFkZmQtMThiYi00N2JhLTk2YzItZTE5ZGUxZTIyZDVkXkEyXkFqcGc@"),
    ("tt0291172", "The Son", 2002, "4.0", False, "MV5BNzFkMTE2OTEtOTM4Ny00YzZiLTkxYzEtNWQ3N2I5YTg1ZjRiXkEyXkFqcGc@"),
    ("tt2194499", "About Time", 2013, "", True, "MV5BMTA1ODUzMDA3NzFeQTJeQWpwZ15BbWU3MDgxMTYxNTk@"),
    ("tt2948372", "Soul", 2020, "5.0", False, "MV5BZTZkYjA5MDEtMjY1ZC00ODk5LThjOTUtZDYxODEzYWNjMTU2XkEyXkFqcGc@"),
    ("tt0120382", "The Truman Show", 1998, "5.0", False, "MV5BNzA3ZjZlNzYtMTdjMy00NjMzLTk5ZGYtMTkyYzNiOGM1YmM3XkEyXkFqcGc@"),
    ("tt14039582", "Drive My Car", 2021, "5.0", False, "https://a.ltrbxd.com/resized/film-poster/6/7/9/2/9/1/679291-drive-my-car-0-600-0-900-crop.jpg?v=9e1f7c9f35"),
    ("tt31711040", "Look Back", 2024, "5.0", False, "https://a.ltrbxd.com/resized/film-poster/1/1/2/7/6/6/9/1127669-look-back-0-600-0-900-crop.jpg?v=6a67407577"),
    ("tt30144839", "One Battle After Another", 2025, "4.5", False, "MV5BMzBkZmQ0NjMtNTZlMy00ZjdlLTg5ODUtYWFlNGM0YzE3MTg0XkEyXkFqcGc@"),
    ("tt12042730", "Project Hail Mary", 2026, "4.5", False, "MV5BNTkwNzJiYTctNzI3NC00NjE1LTlhYjktY2Q5MTdmMWFmNzcxXkEyXkFqcGc@"),
    ("tt9586294", "Better Days", 2019, "4.5", False, "https://a.ltrbxd.com/resized/film-poster/5/0/4/2/3/5/504235-better-days-0-600-0-900-crop.jpg?v=f4808eb58f"),
    ("tt10366460", "CODA", 2021, "4.5", False, "MV5BNzIzOTNjOTQtM2QzOC00NjFlLTljZDUtZmI4Yjg1YTkyMTBiXkEyXkFqcGc@"),
    ("tt2278388", "The Grand Budapest Hotel", 2014, "4.5", False, "MV5BMzM5NjUxOTEyMl5BMl5BanBnXkFtZTgwNjEyMDM0MDE@"),
    ("tt0105323", "Scent of a Woman", 1992, "4.5", False, "MV5BNzc5ODg2NzMtYTQ4MS00MWFiLWI5NWMtNWNkODNmZjE0ZGVjXkEyXkFqcGc@"),
]


def stars(r):
    if not r:
        return ""
    v = float(r)
    full = int(v)
    return "★" * full + ("½" if v - full >= 0.5 else "")


def movies_html():
    cards = []
    for imdb, title, year, rating, fav, poster in MOVIES:
        st = stars(rating)
        cards.append(
            f'<a class="movie" href="https://www.imdb.com/title/{imdb}/" target="_blank" rel="noopener">'
            f'<img src="{poster if poster.startswith("http") else f"https://m.media-amazon.com/images/M/{poster}._V1_QL75_UX300_.jpg"}" alt="{esc(title)} poster" loading="lazy">'
            f'<span class="movie-title">{esc(title)}</span>'
            + (f'<span class="movie-fav">favorite</span>' if fav else
               f'<span class="movie-stars" aria-label="{rating} out of 5">{st}</span>' if st else "")
            + "</a>")
    return (f'<div class="movies">{"".join(cards)}</div>'
            f'<p class="movies-note">My favorites and the movies I rated highest.</p>')


# Coursework from the CV education section, shown as tags on the about page.
COURSEWORK = [
    ("UW–Madison", ["Facilities Planning", "Signals and Systems",
                    "Industrial Data Analysis", "Simulation &amp; Probabilistic Modeling",
                    "Decision Analysis"]),
    ("Ajou University", ["Quality Engineering", "Reliability Engineering", "Manufacturing Engineering",
                         "IE Machine Learning"]),
]

# Short version of the skills list, shown as tags on the about page.
SKILLS = [
    ("Languages", ["Python", "C++", "R", "MATLAB", "C#"]),
    ("ML &amp; vision", ["PyTorch", "TensorFlow", "Detectron2", "OpenCV", "scikit-learn", "XGBoost", "LightGBM", "LoRA", "Faster R-CNN", "YOLO"]),
    ("Signal processing", ["FFT", "STFT spectrograms", "acoustic equalization", "template matching"]),
    ("Optimization", ["MILP", "CP-SAT", "SMAA", "discrete-event simulation"]),
    ("Tools", ["pandas", "Git", "CMake", "FastAPI", "QGIS", "Unity"]),
]

# Keep in sync with the PDF CV.
CV_SECTIONS = [
    ("Research Interests", [
        ("", "", "Multimodal data analysis, machine learning, in-situ process monitoring, federated learning", []),
    ]),
    ("Education", [
        ("University of Wisconsin–Madison", "Sep 2026 – May 2027 (expected)", "M.S. in Industrial &amp; Systems Engineering · Advisor: Prof. Hantang Qin · GPA 3.91/4.0",
         ["Visiting International Student in ISyE, Sep 2025 – May 2026",
          "Coursework in Signals and Systems, Industrial Data Analysis, Simulation &amp; Probabilistic Modeling, Decision Analysis"]),
        ("Ajou University, Suwon, South Korea", "Mar 2023 – Aug 2026", "B.S. in Industrial Engineering · Advisor: Prof. Jooyeon Lee · GPA 4.26/4.5 · Class rank 1/139",
         ["Coursework in Quality Engineering, Reliability Engineering, Manufacturing Engineering, IE Machine Learning"]),
    ]),
    ("Publications", [
        ("Federated Learning-Based Regression Framework to Predict Printed Line Width in Electrohydrodynamic Inkjet Printing", "2026",
         "P. Zhang, <b>J. Yun</b>, and H. Qin · <i>Manufacturing Letters</i> 49, pp. 1298–1307 (NAMRC 54) · <a href=\"https://www.sciencedirect.com/science/article/pii/S2213846326001963\">paper</a>", []),
        ("End-to-End Computer Vision Pipeline for Perforation Defect Detection and Classification in Industrial Imaging", "Jun 2026",
         "<b>J. Yun</b>, H. Ouidadi, K. Alharbi, P. Zhang, and H. Qin · IEOM Society International · <a href=\"https://index.ieomsociety.org/index.cfm/item/64561\">paper</a>", []),
        ("Deep Learning-Based Perforation Defect Detection and Classification for Automated Industrial Inspection: An Industry Case Study", "Under review",
         "H. Ouidadi, <b>J. Yun</b>, K. Alharbi, P. Zhang, and H. Qin · NAMRC 55, 2027", []),
        ("An Online Vision-Language Monitoring and Advisory System for Micro- and Nano-Manufacturing", "Abstract submitted",
         "P. Zhang, H. Ouidadi, <b>J. Yun</b>, and H. Qin · IISE Annual Conference, 2027", []),
        ("Material-Aware Acoustic Monitoring for Density Prediction in Laser Powder Bed Fusion", "In preparation",
         "<b>J. Yun</b>, H. Ouidadi, Z. D'Amico, A. Wadhwa, and H. Qin", []),
    ]),
    ("Research Experience", [
        ("FEAP Lab, UW–Madison", "Sep 2026 – present", "Team Lead, Multimodal Process Monitoring for Metal AM · Prof. Hantang Qin",
         ["Lead the FIRE MBSE TG3 acoustic team and built an acoustic and video monitoring pipeline for LPBF that predicts per-sample ductility and yield strength for the DOE FIRE project",
          "Segmented 209 layers from 5 hours of build audio, where earlier approaches gave 415–3,039 false boundaries, and detected 95 laser-off intervals from about 620k video frames in 2.5 minutes",
          "Located 331 of 353 build-plate samples in chamber-camera frames (median error 1.05 px) and split the build audio into part-level clips for 151 samples",
          "Showed that acoustic features recover laser power at R² 0.96–0.97, and that a two-stage model through process parameters lifts density prediction from R² 0.33 to 0.63"]),
        ("LAMM Lab, Purdue University", "Jun – Aug 2026", "Research Intern · Prof. Martin Jun",
         ["Synchronized audio, video, and machine logs for a DED isolation experiment and found a laser-linked 7–8.5 kHz burst that band energy could not detect and the laser-off control run did not show",
          "Proposed a targetless calibration method for commercial-vehicle fisheye cameras with Miratek and Hyundai Translead, reaching a median roll error of 1.21–1.68° on 232 camera views"]),
        ("Department of Industrial &amp; Systems Engineering, UW–Madison", "Jan – May 2026", "Independent Study · Prof. Kaibo Liu · mentor Ying Fu",
         ["Proposed a cross-silo federated learning framework for bandwidth-constrained RUL prediction and formalized selection-induced heterogeneity between sensor selection and model parameters",
          "Built federated benchmarks on NASA C-MAPSS FD001–FD004, including FedAvg, FedProx, hierarchical FL, and a LoRA rank ablation"]),
        ("FEAP Lab, UW–Madison", "Sep 2025 – May 2026", "Research Assistant · Prof. Hantang Qin",
         ["Built XGBoost baselines and the data pipeline for 8 EHD printing systems (1,185 runs) and showed the best single-client model falls below zero R² on 4 of 8 clients, which motivated federated training",
          "Co-developed an adaptive-thresholding pseudo-labeler (93.4% localization) and selected 900 of 25,000 images for labeling",
          "Rebuilt the lost detection pipeline in Detectron2 (AP50 97.6) and designed a center-based metric after finding that over-padded boxes made IoU penalize accurate detections"]),
        ("New Industrial Convergence R&amp;D Lab, Ajou University", "Mar 2023 – Aug 2025", "Undergraduate Research Intern · Prof. Jooyeon Lee",
         ["Developed anomaly detection on solar panel telemetry in a funded project with KOMIPO and Kernelog, and built API data pipelines for digital-twin monitoring",
          "Led a microfluidic sweat-patch project with image-based pH sensing and gave an oral presentation at the Korean Society of Systems Engineering (May 2025)"]),
    ]),
    ("Honors &amp; Awards", [
        ("IEOM Senior Capstone Design Competition 2026, 2nd Place", "Jun 2026", "", []),
        ("<a href=\"https://www.iise.org/Details.aspx?id=52424\">IISE QCRE Data Challenge 2026</a>, 3rd Place (of 33 teams)", "May 2026", "", []),
        ("Merit Scholarship, UW–Madison ISyE", "Sep 2025 – May 2026", "", []),
        ("UW–Madison LikeLion Hackathon 2026, 1st Place", "Apr 2026", "", []),
        ("Cursor Hackathon 2026, Finalist", "Apr 2026", "", []),
        ("UW–Madison College of Engineering <a href=\"https://engineering.wisc.edu/news/hackathon-makerthon-brings-students-together-to-solve-industry-challenges/\">Makerthon</a>, 4th Place", "Sep 2025", "", []),
        ("Ajou University Scholarships (about $20,000 total)", "Mar 2023 – Sep 2025", "", []),
        ("Field-based Technical Problem Solving Project, MOTIR, South Korea, 2nd Place", "Nov 2024", "", []),
        ("Public Data Analysis Idea Contest, Seongnam City, South Korea, 3rd Place", "Jul 2024", "", []),
        ("Guwon Scholarship, South Korea (top 4%)", "Sep 2023 – Jul 2024", "", []),
        ("10th Ajou Hidden Champion Contest, 1st Place", "Aug 2023", "", []),
    ]),
    ("Entrepreneurship", [
        ("Co-Founder &amp; COO, RTOS (Real to Sim), <a href=\"https://www.rltosim.com/\">rltosim.com</a>", "Oct 2026 – present", "",
         ["Turns one site video into a robot-ready digital twin (3D Gaussian splatting, Isaac Sim) for pre-deployment testing"]),
        ("Co-Technical Lead, NSF I-Corps Quantum+X", "Sep – Oct 2026", "",
         ["Interviewed quantum-industry leaders (Quantinuum, Microsoft Quantum, IonQ, and others) on AI for fusion research"]),
        ("Co-Entrepreneurial Lead, NSF I-Corps BOOST, Great Lakes Regional Hub", "Jun – Aug 2026", "", []),
    ]),
    ("Teaching", [
        ("Incoming Teaching Assistant, ISyE 312 Data Management and Analysis", "Spring 2027", "UW–Madison", []),
        ("Reader and Grader, ISyE 320 Simulation and Probabilistic Modeling", "Sep 2026 – present", "UW–Madison · Prof. Qiaomin Xie",
         ["Sole grader for 80+ students, grading homework and giving feedback"]),
        ("Teaching Assistant, KIAT Data Analytics Program", "Jun – Aug 2026", "Purdue University · Prof. Martin Jun",
         ["Ran hands-on Python labs for 90+ students across 20 sessions, with bilingual English and Korean support"]),
        ("Teaching Assistant, Future Industrial Revolution and Technology Start-Up", "Jul 2025", "Ajou University · Prof. Jinam Wang",
         ["Organized the final presentation event for 50+ students and facilitated team project sessions"]),
    ]),
    ("Selected Projects", [
        ("Enveda CASMI 2026 (Kaggle)", "Sep 2026 – present", "Molecule identification from mass spectra, 5,300+ teams", []),
        ("Polaris MindGraph", "Apr 2026", "Literature-grounded knowledge graph tool, Cursor Hackathon Finalist", []),
        ("Incident Copilot", "Apr 2026", "AI incident-response console, LikeLion Hackathon 1st Place", []),
        ("OraQ", "Jan – Apr 2026", "Backend and dataset for AI oral cancer screening, LikeLion US Data Science Team", []),
    ]),
    ("Leadership &amp; Service", [
        ("Notetaker, McBurney Disability Resource Center, UW–Madison", "Sep 2025 – May 2026", "", []),
        ("Public Relations Manager and Data Science Team Member, LikeLion US, UW–Madison", "Jan 2026 – present", "", []),
        ("Vice President and Treasurer, WAI Career Organization, Ajou University IE", "Sep 2023 – Aug 2024", "", []),
    ]),
    ("Technical Skills", [
        ("Programming", "", "Python, R, C++, MATLAB, C#, Git, CMake, FastAPI", []),
        ("ML &amp; Vision", "", "PyTorch, Detectron2, OpenCV, scikit-learn, Faster R-CNN, YOLO, LSTM, LoRA, XGBoost", []),
        ("Optimization &amp; Signals", "", "MILP, CP-SAT (OR-Tools), SimPy, Arena, FFT, STFT, acoustic equalization, template matching", []),
    ]),
]

# =====================================================================
# TEMPLATES
# =====================================================================

NAV = [("About", ""), ("Publications", "publications/"), ("Projects", "projects/"), ("News", "news/"), ("CV", "cv/")]


def asset_version(rel):
    """Short content hash, so browsers fetch the new file after each change."""
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def esc(s):
    return html.escape(s, quote=True)


def social(p):
    return f"""<div class="social-icons header-links">
<a href="mailto:{SITE['email']}" title="email" aria-label="Email"><i class="fa-solid fa-envelope"></i></a>
<a href="{SITE['scholar']}" title="Google Scholar" aria-label="Google Scholar"><i class="ai ai-google-scholar"></i></a>
<a href="{SITE['github']}" title="GitHub" aria-label="GitHub"><i class="fa-brands fa-github"></i></a>
<a href="{SITE['linkedin']}" title="LinkedIn" aria-label="LinkedIn"><i class="fa-brands fa-linkedin"></i></a>
</div>"""


def page(title, active, p, body, description="", path="", head_extra=""):
    """p is the relative prefix back to the site root ('' or '../' etc.)."""
    act = ' class="active"'
    nav = "\n".join(
        f'<li><a href="{p}{href}"{act if name == active else ""}>{name}</a></li>' for name, href in NAV
    )
    left = f'<a class="navbar-brand" href="{p}">{SITE["first"]} {SITE["last"]}</a>'
    full_title = f"{SITE['first']} {SITE['last']}" if active == "About" else f"{title} | {SITE['first']} {SITE['last']}"
    desc = description or "Joanne Yun: M.S. student in Industrial & Systems Engineering at UW–Madison (May 2027) working on machine learning for manufacturing and acoustic process monitoring. Applying to Ph.D. programs for Fall 2027."
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{esc(SITE['full'])}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<link rel="canonical" href="{SITE['url']}{path}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE['url']}{path}">
<meta property="og:image" content="{SITE['url']}assets/img/prof_pic.jpg">
<meta name="twitter:card" content="summary">
{head_extra}
<link rel="icon" type="image/png" href="{p}assets/img/favicon.png?v={asset_version('assets/img/favicon.png')}">
<link rel="apple-touch-icon" href="{p}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/academicons/1.9.4/css/academicons.min.css">
<link rel="stylesheet" href="{p}assets/css/main.css?v={asset_version('assets/css/main.css')}">
<script src="{p}assets/js/main.js?v={asset_version('assets/js/main.js')}"></script>
</head>
<body>
<header class="navbar">
<div class="container">
{left}
<button class="nav-toggle" aria-label="Toggle navigation" aria-expanded="false"><i class="fa-solid fa-bars"></i></button>
<ul class="nav-links">
{nav}
<li><button class="theme-toggle" title="Toggle dark mode" aria-label="Toggle dark mode"><i class="fa-solid fa-moon"></i><i class="fa-solid fa-sun"></i></button></li>
</ul>
</div>
</header>
<main class="container">
{body}
</main>
<footer>© 2026 {esc(SITE['full'])}. Last updated {SITE['updated']}.</footer>
</body>
</html>
"""


def news_table(items, p=""):
    rows = []
    for it in items:
        d, t = it[0], it[1]
        photos = it[2] if len(it) > 2 else []
        pics = ""
        if photos:
            pics = '<div class="gallery news-photos">' + "".join(
                f'<img src="{p}assets/img/news/{f}" alt="{esc(alt)}" loading="lazy">' for f, alt in photos) + "</div>"
        rows.append(f"<tr><th>{d}</th><td>{t}{pics}</td></tr>")
    return f'<table class="news-table">{"".join(rows)}</table>'


def authors_html(authors):
    out = []
    for a in authors:
        out.append(f'<span class="me">{a}</span>' if a in ME else a)
    if len(out) == 1:
        return out[0]
    if len(out) == 2:
        return f"{out[0]} and {out[1]}"
    return ", ".join(out[:-1]) + ", and " + out[-1]


def pub_item(pub, p):
    links = []
    if pub["abstract"]:
        links.append(f'<button data-toggle="abs-{pub["key"]}">abstract</button>')
    for label, href in pub["links"]:
        h = href if href.startswith("http") else p + href
        links.append(f'<a href="{h}">{label if label == "DOI" else label.lower()}</a>')
    if pub["bibtex"]:
        links.append(f'<button data-toggle="bib-{pub["key"]}">bibtex</button>')
    thumb = ""
    award = f'<div class="award">{pub["award"]}</div>' if pub["award"] else ""
    date = (f", {pub['date']}" if pub["venue"] else pub["date"]) if pub["date"] and pub["date"] not in pub["venue"] else ""
    abs_div = f'<div class="abstract" id="abs-{pub["key"]}">{esc(pub["abstract"])}</div>' if pub["abstract"] else ""
    bib_div = f'<div class="bibtex" id="bib-{pub["key"]}"><pre>{esc(pub["bibtex"])}</pre></div>' if pub["bibtex"] else ""
    return f"""<li><div class="pub">
<div class="abbr-col"><span class="abbr">{pub['abbr']}</span></div>
<div class="body">
<div class="title">{pub['title']}</div>
<div class="author">{authors_html(pub['authors'])}</div>
{f'<div class="periodical">{pub["venue"]}{date}</div>' if pub['venue'] or date else ''}
{award}
<div class="links">{''.join(links)}</div>
{abs_div}{bib_div}
</div></div></li>"""


def skills_html(groups=None):
    rows = "".join(f'<dt>{label}</dt><dd>{", ".join(tags)}</dd>' for label, tags in (groups or SKILLS))
    return f'<dl class="facts">{rows}</dl>'


def person_schema():
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": SITE["full"],
        "alternateName": f"{SITE['first']} {SITE['last']}",
        "url": SITE["url"],
        "image": SITE["url"] + "assets/img/prof_pic.jpg",
        "email": "mailto:" + SITE["email"],
        "jobTitle": "Graduate Research Assistant",
        "affiliation": {"@type": "CollegeOrUniversity", "name": "University of Wisconsin–Madison"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Ajou University"},
        "knowsAbout": ["Machine learning for manufacturing", "Acoustic process monitoring",
                       "In-situ process monitoring", "Federated learning", "Computer vision"],
        "sameAs": [SITE["scholar"], SITE["github"], SITE["linkedin"]],
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def build_404():
    body = """
<div class="post-header">
<h1 class="post-title">Page not found</h1>
<p class="post-description">That page doesn't exist, or it moved. Try the <a href="/">home page</a> or the <a href="/projects/">projects</a>.</p>
</div>
"""
    # Served from any URL depth, so this page uses root-absolute paths.
    write("404.html", page("Not found", "", "/", body))


def build_sitemap():
    paths = ["", "publications/", "projects/", "news/", "cv/"] + [f"projects/{r['slug']}/" for r in RESEARCH]
    urls = "\n".join(f"  <url><loc>{SITE['url']}{x}</loc></url>" for x in paths)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}sitemap.xml\n")


def build_about():
    p = ""
    selected = "\n".join(pub_item(x, p) for x in PUBS if x["selected"])
    body = f"""
<div class="post-header">
<h1 class="post-title">Junghyun (Joanne) Yun</h1>
<p class="post-description">M.S. student in Industrial &amp; Systems Engineering, UW–Madison</p>
{social("")}
</div>
<article class="clearfix">
<div class="profile">
<img src="assets/img/prof_pic.jpg" alt="Joanne Yun">
<div class="caption">KSEA Midwest Regional Conference, Chicago</div>
</div>
<div class="about-text">{ABOUT_HTML}</div>
</article>

<h2 class="section-title">Selected publications</h2>
<ol class="bibliography">{selected}</ol>
<p class="more"><a href="publications/">All publications</a></p>

<h2 class="section-title">My life graph</h2>
<p class="post-description">Use the arrows, or click a point.</p>
{journey_html()}

<h2 class="section-title">Skills</h2>
{skills_html()}

<h2 class="section-title">Selected coursework</h2>
{skills_html(COURSEWORK)}

<h2 class="section-title">Watching</h2>
{movies_html()}

<div class="visit" aria-live="off"><span class="visit-label">This visit</span><span><b id="v-time">0s</b> on this page</span><span><b id="v-scroll">0%</b> deepest scroll</span></div>
"""
    write("index.html", page("about", "About", p, body, head_extra=person_schema()))


def build_publications():
    p = "../"
    parts = []
    year = None
    for pub in PUBS:
        if pub["year"] != year:
            if year is not None:
                parts.append("</ol>")
            year = pub["year"]
            parts.append(f'<h2 class="year-heading">{year}</h2><ol class="bibliography">')
        parts.append(pub_item(pub, p))
    parts.append("</ol>")
    body = f"""
<div class="post-header">
<h1 class="post-title">Publications</h1>
<p class="post-description">Papers, posters, and talks. Also on <a href="{SITE['scholar']}">Google Scholar</a>.</p>
</div>
{''.join(parts)}
"""
    write("publications/index.html", page("Publications", "Publications", p, body, path="publications/"))


def build_projects():
    p = "../"
    hcards = "\n".join(
        f"""<a class="hcard" href="{r['slug']}/">
<div class="thumb" style="background-image:url('{p}{r['img']}')"></div>
<div class="card-body">
<h3 class="card-title">{r['title']}</h3>
<p class="card-sub">{r['sub']}</p>
<p class="card-text">{r['blurb']}</p>
<p class="card-tags">{' · '.join(r['tags'])}</p>
</div></a>"""
        for r in RESEARCH
    )
    rows = []
    for b in BUILDS:
        title = f'<a href="{b["url"]}">{b["title"]}</a>' if b["url"] else b["title"]
        thumb = f'<img class="side-thumb" src="{p}{b["img"]}" alt="" loading="lazy">' if b.get("img") else ""
        rows.append(f"""<li class="side-item">{thumb}
<h3 class="side-title">{title}</h3>
<p class="side-sub">{b['sub']}</p>
<p class="side-text">{b['text']} <span class="side-tags">{' · '.join(b['tags'])}</span></p>
</li>""")
    body = f"""
<div class="post-header">
<h1 class="post-title">Projects</h1>
</div>
<h2 class="section-title">Research</h2>
<div class="proj-list">{hcards}</div>
<h2 class="section-title">Other projects</h2>
<ul class="side-list">{''.join(rows)}</ul>
"""
    write("projects/index.html", page("Projects", "Projects", p, body, path="projects/"))

    for r in RESEARCH:
        pp = "../../"
        body = f"""
<div class="post-header">
<h1 class="post-title">{r['title']}</h1>
<p class="post-description">{r['sub']} · {r['meta']}</p>
</div>
<div class="content">{r['body']}</div>
<a class="back-link" href="../">All projects</a>
"""
        write(f"projects/{r['slug']}/index.html", page(r["title"], "Projects", pp, body, r["blurb"], path=f"projects/{r['slug']}/"))


def build_news():
    p = "../"
    # Links inside news items are written relative to the site root.
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    def when(n):
        m, y = n[0].split()
        return (int(y), months.index(m))
    news = sorted(NEWS, key=when, reverse=True)  # stable, so same-month items keep their order
    items = [(n[0], n[1].replace('href="projects/', f'href="{p}projects/').replace('href="publications/', f'href="{p}publications/'), *n[2:]) for n in news]
    body = f"""
<div class="post-header"><h1 class="post-title">News</h1></div>
{news_table(items, p)}
"""
    write("news/index.html", page("News", "News", p, body, path="news/"))


def build_cv():
    p = "../"
    secs = []
    for name, items in CV_SECTIONS:
        rows = []
        for what, when, detail, bullets in items:
            if what or when:
                rows.append(f'<div class="cv-item"><span class="what">{what}</span><span class="when">{when}</span></div>')
            if detail:
                rows.append(f'<p class="cv-detail">{detail}</p>')
            if bullets:
                rows.append("<ul>" + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>")
        secs.append(f'<section class="cv-section"><h2>{name}</h2>{"".join(rows)}</section>')
    body = f"""
<div class="cv-head">
<div class="post-header"><h1 class="post-title">CV</h1><p class="post-description">Last updated {SITE['updated']}.</p></div>
<a class="pdf-btn" href="{p}{SITE['cv_pdf']}" target="_blank" rel="noopener"><i class="fa-solid fa-file-pdf"></i> PDF</a>
</div>
{''.join(secs)}
"""
    write("cv/index.html", page("CV", "CV", p, body, path="cv/"))


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote", rel)


if __name__ == "__main__":
    build_about()
    build_publications()
    build_projects()
    build_news()
    build_cv()
    build_404()
    build_sitemap()
    # GitHub Pages: serve files as-is (no Jekyll processing of the _build folder).
    open(os.path.join(ROOT, ".nojekyll"), "w").close()
