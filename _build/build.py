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
    "updated": "November 18, 2026",
    "url": "https://joannemiki57.github.io/",
}

ABOUT_HTML = """
<p class="phd-callout"><b>I'm applying to Ph.D. programs for Fall 2027.</b> I'll finish my M.S. at UW–Madison in May 2027. <a href="cv/">CV</a> · <a href="mailto:jyun45@wisc.edu">email</a></p>

<p>I'm a master's student in <a href="https://engineering.wisc.edu/department/industrial-systems-engineering/">Industrial &amp; Systems Engineering</a> at the <a href="https://www.wisc.edu/">University of Wisconsin–Madison</a>, advised by <a href="https://directory.engr.wisc.edu/ie/faculty/qin_hantang">Prof. Hantang Qin</a>. I've been a research assistant in his <a href="https://feap.wiscweb.wisc.edu/">Flexible Electronics &amp; Additive Printing (FEAP) Lab</a> since fall 2025, when I first came to Madison as a visiting student. In spring 2026 I also did an independent study with <a href="https://directory.engr.wisc.edu/ie/faculty/liu_kaibo">Prof. Kaibo Liu</a> on federated learning for remaining-useful-life prediction. This past summer I was a research intern in Prof. Martin Jun's Laboratory for Advanced Multiscale Manufacturing (LAMM) at Purdue University.</p>

<p>I did my B.S. in Industrial Engineering at <a href="https://www.ajou.ac.kr/en/index.do">Ajou University</a> in Suwon, South Korea, where I finished first in my class of 139. At Ajou I worked in Prof. Jooyeon Lee's New Industrial Convergence R&amp;D Lab on solar-panel telemetry and a microfluidic sweat sensor.</p>

<p>I work on machine learning for manufacturing, mostly in-situ process monitoring with more than one kind of data. Lately that means <b>sound</b>. Can a microphone next to a machine tell us what is happening in the build, layer by layer? I also work on visual defect inspection, and on federated models that still hold up when the data comes from different machines and labs.</p>

<p>I like to learn new stuff. So far that has meant inkjet printing, the sound of a laser powder bed fusion print, fisheye camera calibration, and an oral cancer screening app, and manufacturing is where most of them meet. Outside the lab I build Lego and keep a long list of movies and books to get through. I also play violin. In 2012 I sat in the front row of the violin section of the UCLA honor orchestra, and <a href="https://www.youtube.com/watch?v=-GKmjYU99sQ&amp;t=1438s">it was on TV</a>.</p>

<p>Feel free to <a href="mailto:jyun45@wisc.edu">reach out</a> if you'd like to chat!</p>
"""

# (date, html). Newest first.
NEWS = [
    ("Nov 2026", 'Our perforation defect paper is under review at NAMRC 55, and an abstract on vision-language monitoring for micro- and nano-manufacturing was submitted to the IISE Annual Conference 2027. See <a href="publications/">publications</a>.'),
    ("Sep 2026", 'Leading the acoustic team on a DOE FIRE project, monitoring <a href="projects/lpbf-acoustics/">laser powder bed fusion builds with sound and video</a> to predict ductility and yield strength of each printed sample.'),
    ("Sep 2026", "Started my M.S. in Industrial &amp; Systems Engineering at UW–Madison, continuing in Prof. Hantang Qin's FEAP Lab. I'm also the reader/grader for ISyE 320 (Simulation and Probabilistic Modeling) this fall."),
    ("Sep 2026", "Co-Technical Lead for NSF I-Corps Quantum+X, interviewing people at Quantinuum, Microsoft Quantum, IonQ, and others about how quantum technology could support an LLM for fusion research."),
    ("Jun 2026", 'Our paper <a href="publications/">“Federated Learning-Based Regression Framework to Predict Printed Line Width in Electrohydrodynamic Inkjet Printing”</a> was presented at NAMRC 54 (MSEC 2026) and published in <i>Manufacturing Letters</i>.'),
    ("Jun 2026", 'Our perforation defect detection work won 2nd Place at the IEOM Senior Capstone Design Competition in Milwaukee, after placing 3rd of 33 teams in the IISE QCRE Data Challenge.'),
    ("Jun 2026", 'Started a summer research internship at Purdue LAMM with Prof. Martin Jun, working on <a href="projects/ded-acoustics/">acoustic monitoring for directed energy deposition</a> and <a href="projects/svm-calibration/">surround-view camera calibration</a>. I also led Python labs for the KIAT Data Analytics Program.'),
    ("Jun 2026", "Co-Entrepreneurial Lead for NSF I-Corps BOOST, interviewing people in nuclear operations about how they manage knowledge."),
    ("Apr 2026", "Presented my research proposal on federated learning for bandwidth-constrained remaining-useful-life prediction, from an independent study with Prof. Kaibo Liu (Jan–May 2026)."),
    ("Apr 2026", '<a href="https://github.com/joannemiki57/IncidentCopilot">Incident Copilot</a> won 1st Place at the UW–Madison LikeLion Hackathon, and <a href="https://github.com/joannemiki57/Polaris">Polaris</a> was a finalist at the UW–Madison Cursor Hackathon.'),
    ("Apr 2026", "Presented OraQ, an AI oral cancer pre-screening app, with the LikeLion Data Science Team. I built the data pipeline and the backend."),
    ("Sep 2025", "Came to UW–Madison as a visiting student in Industrial &amp; Systems Engineering and joined Prof. Hantang Qin's FEAP Lab. Our team took 4th place in the Plexus Challenge at the Engineering Makerthon."),
    ("May 2025", "Presented “Bicycle Lift Installation Optimization based on Spatial Information” at the Korean Society of Systems Engineering."),
    ("Nov 2024", "Our microfluidic sweat-sensing patch won 2nd place in the MOTIR field-based technical problem-solving project."),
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
        "year": "Under review",
        "abbr": "NAMRC 55",
        "abbr_class": "soft",
        "thumb": "assets/img/projects/defect_flow.jpg",
        "title": "Deep Learning-Based Perforation Defect Detection and Classification for Automated Industrial Inspection: An Industry Case Study",
        "authors": ["Hasnaa Ouidadi", "Khawlah Alharbi", "Pengyu Zhang", "Joanne Yun", "Hantang Qin"],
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
        "year": "Under review",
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
        "sub": "UW–Madison FEAP Lab · Sep 2026 to present",
        "img": "assets/img/projects/lpbf_spectrogram.jpg",
        "blurb": "Predicting the ductility and yield strength of each sample on an LPBF build plate from chamber audio and video. The first step was cutting a 5-hour recording into 209 layers automatically.",
        "tags": ["acoustics", "video", "signal processing", "LPBF"],
        "meta": "UW–Madison, Flexible Electronics &amp; Additive Printing Lab · DOE FIRE project · Team lead, acoustic team",
        "body": """
<p>In laser powder bed fusion (LPBF), a recoater spreads powder and a laser melts each layer, and a microphone and a camera in the chamber record all of it. For a DOE FIRE project on EUROFER97 steel, we want to predict the <b>ductility and yield strength</b> of each printed sample from those recordings. On a multi-hour build, cutting the audio into layers and locating every sample both have to be automatic before any modeling starts.</p>

<div class="figure"><img src="../../assets/img/projects/lpbf_spectrogram.jpg" alt="Spectrogram of LPBF chamber audio for one layer"><figcaption>Chamber microphone spectrogram for a single layer, after cleaning.</figcaption></div>

<h3>What I built</h3>
<ul>
<li>Found all 209 layers in a 5-hour build by template matching on the recoater sound, after acoustic equalization. Earlier RMS and watchdog methods produced 415 to 3,039 false layer boundaries on the same recording.</li>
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
        "img": "assets/img/projects/ded_spectrogram.jpg",
        "blurb": "Separating what the laser, the powder feed, and the motion system each sound like. A 7–8.5 kHz burst shows up in laser-on runs and not in the laser-off control, so it may belong to the laser itself.",
        "tags": ["acoustics", "DED", "synchronization"],
        "meta": "Purdue University, Laboratory for Advanced Multiscale Manufacturing · Prof. Martin Jun · Research intern",
        "body": """
<p>A directed energy deposition (DED) machine is loud, and most of that noise has nothing to do with the melt pool. So the first job was to work out which subsystem makes which sound.</p>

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
        "blurb": "Calibrating commercial-vehicle fisheye cameras without printed targets, using the vehicle's own body edge. Median roll error of 1.21–1.68° across 232 real camera views.",
        "tags": ["computer vision", "calibration", "OpenCV", "C++"],
        "meta": "Purdue University, Laboratory for Advanced Multiscale Manufacturing · Prof. Martin Jun · with Miratek and Hyundai Translead",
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
        "blurb": "Predicting printed line width across eight printing systems without pooling their data. A model that scores R² = 0.983 at home can go negative on someone else's printer.",
        "tags": ["federated learning", "XGBoost", "additive manufacturing"],
        "meta": "UW–Madison, Flexible Electronics &amp; Additive Printing Lab · with Pengyu Zhang and Prof. Hantang Qin · <a href=\"https://doi.org/10.1016/j.mfglet.2026.08.036\">Paper (DOI)</a>",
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
        "sub": "UW–Madison FEAP Lab · 2025–2026 · IEOM 2nd place · IISE QCRE Data Challenge 3rd of 33",
        "img": "assets/img/projects/defect_poster.jpg",
        "blurb": "Choosing 900 of 25,000 production images to label, pseudo-labeling the rest (93.4% of defect regions located), and training a Faster R-CNN detector.",
        "tags": ["object detection", "pseudo-labeling", "Faster R-CNN"],
        "meta": "UW–Madison, Flexible Electronics &amp; Additive Printing Lab · co-led with postdoctoral researcher Hasnaa Ouidadi · Prof. Hantang Qin",
        "body": """
<p>An industry partner had about 25,000 unlabeled images of perforated material and needed defects found and classified automatically. Hand-labeling all of them was not an option, so most of the work went into deciding <i>which</i> images to label and how to label the rest automatically.</p>

<div class="figure"><img src="../../assets/img/projects/defect_poster.jpg" alt="IEOM 2026 poster"><figcaption>Our poster at IEOM 2026 in Milwaukee, which won 2nd Place in the Senior Capstone Design Competition. <a href="../../assets/pdf/IEOM2026_poster_Yun.pdf">PDF</a></figcaption></div>

<h3>What I did</h3>
<ul>
<li>Designed the sampling strategy that picked roughly 900 images (informative plus random) out of 25,000 for labeling.</li>
<li>Co-wrote the sampling and pseudo-labeling methods for the manuscript, and evaluated the adaptive-thresholding pseudo-labeler with component ablations and a six-parameter sensitivity analysis.</li>
<li>Under a center-based localization metric, the pseudo-labeler located <b>93.4% of 852 regions</b> across 213 images with 18 false boxes, and stayed at 92–95% across every sensitivity setting.</li>
<li>Designed that center-based metric after finding that over-padded ground-truth boxes made IoU@0.5 penalize detections that were actually correct.</li>
<li>Trained a Faster R-CNN detector (AP50 96.8%) for the IISE QCRE Data Challenge, then reproduced it in Detectron2 (AP 85.0, AP50 97.6 on 178 validation images).</li>
</ul>

<div class="figure"><img src="../../assets/img/projects/defect_flow.jpg" alt="Adaptive thresholding pseudo-label flow"><figcaption>The pseudo-labeling flow: dual-stage detector, geometric filter, dot association, NMS, auto pseudo-label.</figcaption></div>

<div class="figure" style="max-width:520px;margin-left:auto;margin-right:auto"><img src="../../assets/img/projects/defect_f1.jpg" alt="Active learning accuracy gain chart"><figcaption>A second round of training with active-learning curation raised classifier micro-F1 (from the poster).</figcaption></div>
""",
    },
]

# Smaller projects: grid cards, no page of their own.
BUILDS = [
    {"title": "RTOS (Real to Sim)", "icon": "fa-solid fa-robot", "sub": "Co-founder &amp; COO · startup · Oct 2026 to present",
     "text": "Simulates multi-vendor robot teams on a client's own factory floor before they buy. I built the industrial-engineering decision engine, which narrowed 1,219 robot-cell designs to 3.",
     "tags": ["CP-SAT", "MILP", "SimPy"], "url": "https://www.rltosim.com/"},
    {"title": "Enveda CASMI 2026", "icon": "fa-solid fa-flask", "sub": "Kaggle · 5,300+ teams · Sep 2026 to present",
     "text": "Identifying molecules from MS/MS mass spectra. I built a spectrum-to-structure retrieval pipeline, owned the team's DreaMS branch, and audited the reproducibility of every external model we used.",
     "tags": ["LightGBM", "ranking", "PyTorch"], "url": ""},
    {"title": "Incident Copilot", "img": "assets/img/projects/build_incident.jpg", "icon": "fa-solid fa-life-ring", "sub": "1st place · UW–Madison LikeLion Hackathon 2026",
     "text": "An incident-response console that takes raw logs to an action plan, with a person approving each step. Built in a day by a team of three.",
     "tags": ["Next.js", "FastAPI", "SSE"], "url": "https://github.com/joannemiki57/IncidentCopilot"},
    {"title": "Polaris", "img": "assets/img/projects/build_polaris.jpg", "icon": "fa-solid fa-diagram-project", "sub": "Finalist · UW–Madison Cursor Hackathon 2026",
     "text": "Type a research question, get a knowledge graph grounded in real papers from OpenAlex, then expand nodes and chat with the papers.",
     "tags": ["React", "TypeScript", "Gemini"], "url": "https://github.com/joannemiki57/Polaris"},
    {"title": "OraQ", "icon": "fa-solid fa-tooth", "sub": "LikeLion Data Science Team · Spring 2026",
     "text": "Photograph the inside of your mouth and get an oral cancer risk estimate you can track over time. I owned data collection, preprocessing, and the whole backend.",
     "tags": ["backend", "CNN", "mobile"], "url": ""},
    {"title": "PCB Defect Detector", "icon": "fa-solid fa-microchip", "sub": "4th place · Plexus Challenge, UW–Madison Engineering Makerthon 2025",
     "text": "A Raspberry Pi board-inspection prototype. My idea was to skip collecting rare defect images, learn what each component looks like, and flag parts that don't match.",
     "tags": ["Raspberry Pi", "computer vision"], "url": ""},
    {"title": "Solar Panel Anomaly Detection", "icon": "fa-solid fa-solar-panel", "sub": "Ajou University · with Korea Midland Power &amp; Kernelog",
     "text": "API-based telemetry acquisition for a solar-panel digital twin, and an anomaly-detection model on top of it.",
     "tags": ["digital twin", "anomaly detection"], "url": ""},
    {"title": "Microfluidic Sweat Patch", "icon": "fa-solid fa-droplet", "sub": "2nd place · MOTIR field-based problem-solving project 2024 · team lead",
     "text": "A PDMS sweat-extraction patch with colorimetric pH sensing, plus an image-based algorithm that turns sensor color into a pH value.",
     "tags": ["microfluidics", "image analysis"], "url": ""},
    {"title": "Virtual Aircraft Assembly", "icon": "fa-solid fa-plane", "sub": "Ajou University · 2025",
     "text": "A Unity environment for practicing jet-engine assembly and disassembly in 3D.",
     "tags": ["Unity", "C#"], "url": ""},
    {"title": "Bicycle Lift Siting", "icon": "fa-solid fa-map-location-dot", "sub": "Korean Society of Systems Engineering · 2025",
     "text": "Where should a city put bicycle lifts on steep roads? An optimization using QGIS and public spatial data.",
     "tags": ["QGIS", "optimization"], "url": ""},
    {"title": "Trips", "img": "assets/img/projects/build_trips.jpg", "icon": "fa-solid fa-images", "sub": "Personal project · iOS",
     "text": "A SwiftUI app that turns a trip's camera roll into a curated album once the trip is over.",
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
     'Our defect detection model reached AP50 96.8.', 3.75),
    (2026.42, 'm', 'Jun 2026', 'Milwaukee, WI', 'First papers at NAMRC 54 and IEOM',
     'We also won 2nd place at the IEOM capstone competition.', 4.28),
    (2026.45, 'm', 'Jun 2026', 'West Lafayette, IN', 'Research internship at Purdue',
     'I started a summer research internship at Purdue with Prof. Martin Jun.', 4.62),
    (2026.5, 't', 'Summer 2026', 'West Lafayette, IN', 'Laser invisible in band energy',
     'I found a 7–8.5 kHz burst that shows up when the laser turns on and not in the laser-off run.', 4.25),
    (2026.6, 'm', 'Aug 2026', 'Madison, WI', 'B.S., ranked 1st of 139',
     '', 5.56),
    (2026.68, 'm', 'Sep 2026', 'Madison, WI', 'Started M.S. and led the FIRE acoustic team',
     'We monitor laser powder bed fusion builds with audio and video for a DOE project.', 6.34),
    (2026.76, 't', 'Oct 2026', 'Madison, WI', '415–3,039 false layer boundaries',
     'Template matching on the recoater sound found the correct 209 layers.', 6.0),
    (2026.79, 'm', 'Oct 2026', 'Madison, WI', 'Co-founded RTOS',
     'A 4-person startup that turns one site video into a robot-ready digital twin for pre-deployment testing.', 6.9),
    (2026.82, 't', 'Fall 2026', 'Madison, WI', 'Acoustic-only density model at R² 0.33',
     'Adding process parameters as a middle step raised it to R² 0.63.', 6.6),
    (2026.88, 'm', 'Nov 2026', 'Madison, WI', 'NAMRC 55 and IISE 2027 submissions',
     "I'm applying to Ph.D. programs for Fall 2027.", 9.4),
    (2027.67, 'n', 'Fall 2027', '?', 'Ph.D., Fall 2027',
     '', 14.0),
]

JOURNEY_LINKS = {
    "Violin, UCLA honor orchestra": ("Watch the video", "https://www.youtube.com/watch?v=-GKmjYU99sQ&t=1438s"),
    "2nd Place, MOTIR field problem-solving project": ("Watch the video", "https://www.youtube.com/watch?v=9Ye599XDxEA&t=214s"),
    "3rd of 33, IISE QCRE Data Challenge": ("See the LinkedIn post", "https://www.linkedin.com/feed/update/urn:li:share:7450645378946846720/"),
    "Co-founded RTOS": ("Visit the website", "https://www.rltosim.com/"),
}
YEAR_TICKS = [2004, 2014, 2019, 2023, 2025, 2026, 2027]
SPLIT = 2023.0          # left of this the x axis is squeezed, right of it zoomed in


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
    W, H = 800, 292
    X0, XS, X1 = 30, 238, 770          # left edge, era split, right edge
    Y0, Y1 = 262, 12                   # baseline and top (the ? node sits at the top)
    early = [j for j in JOURNEY if j[0] < SPLIT]
    late = [j for j in JOURNEY if j[0] >= SPLIT]
    # Points are spaced evenly within each era, so dense years stay readable.
    knots = [(j[0], X0 + 6 + i * (XS - 26 - X0) / (len(early) - 1)) for i, j in enumerate(early)]
    knots += [(j[0], XS + 22 + i * (X1 - 12 - XS - 22) / (len(late) - 1)) for i, j in enumerate(late)]

    def fx(t):
        if t <= knots[0][0]:
            return knots[0][1]
        for (t0, x0), (t1, x1) in zip(knots, knots[1:]):
            if t0 <= t <= t1:
                return x0 + (x1 - x0) * (t - t0) / (t1 - t0)
        return X1
    fy = lambda lv: Y0 - 10 - lv * (Y0 - 10 - Y1) / 14

    solid = [j for j in JOURNEY if j[1] != "n"]
    xs = [fx(j[0]) for j in solid]
    ys = [fy(j[6]) for j in solid]
    path = _hermite_path(xs, ys)
    area = path + f" L{xs[-1]:.1f},{Y0} L{xs[0]:.1f},{Y0} Z"
    nxt = JOURNEY[-1]
    nx, ny = fx(nxt[0]), fy(nxt[6])

    pts, data = [], []
    for i, (t, kind, dlab, place, title, text, lv) in enumerate(JOURNEY):
        x, y = fx(t), fy(lv)
        shape = {
            "m": f'<circle class="jg-dot" cx="{x:.1f}" cy="{y:.1f}" r="5"/>',
            "t": f'<polygon class="jg-dot jg-twist" points="{x:.1f},{y - 6.5:.1f} {x + 6.5:.1f},{y:.1f} {x:.1f},{y + 6.5:.1f} {x - 6.5:.1f},{y:.1f}"/>',
            "u": f'<circle class="jg-ring" cx="{x:.1f}" cy="{y:.1f}" r="11"/><circle class="jg-dot jg-turn" cx="{x:.1f}" cy="{y:.1f}" r="6"/>',
            "n": f'<circle class="jg-dot jg-next" cx="{x:.1f}" cy="{y:.1f}" r="9"/><text class="jg-q" x="{x:.1f}" y="{y + 4.5:.1f}">?</text>',
        }[kind]
        pts.append(f'<g class="jg-pt" data-i="{i}" aria-label="{esc(dlab + ": " + title)}">'
                   f'<circle class="jg-hit" cx="{x:.1f}" cy="{y:.1f}" r="11"/>{shape}</g>')
        link = JOURNEY_LINKS.get(title)
        data.append({"date": dlab, "place": place, "title": title, "text": text,
                     "link": link[1] if link else "", "linkLabel": link[0] if link else "",
                     "kind": {"m": "milestone", "t": "plot twist", "u": "turning point", "n": "next"}[kind]})

    years = "".join(
        f'<line class="jg-tick" x1="{fx(y):.1f}" x2="{fx(y):.1f}" y1="{Y0}" y2="{Y0 + 6}"/>'
        f'<text class="jg-year{' jg-minor' if y == 2019 else ''}" x="{fx(y):.1f}" y="{Y0 + 22}">{y}</text>' for y in YEAR_TICKS)
    svg = f"""<svg class="jg-svg" viewBox="0 0 {W} {H}" role="group" aria-label="Life graph, 2004 to 2027">
<path class="jg-area" d="{area}"/>
<path class="jg-line" d="{path}"/>
<path class="jg-future" d="M{xs[-1]:.1f},{ys[-1]:.1f} Q{nx - 6:.1f},{ys[-1]:.1f} {nx:.1f},{ny:.1f}"/>
<line class="jg-axis" x1="{X0}" x2="{X1}" y1="{Y0}" y2="{Y0}"/>
{years}
{''.join(pts)}
</svg>"""
    legend = ('<span class="jg-key"><i class="jg-k-m"></i>milestone</span>'
              '<span class="jg-key"><i class="jg-k-t"></i>plot twist</span>'
              '<span class="jg-key"><i class="jg-k-u"></i>turning point</span>')
    return f"""<div class="journey" data-start="{len(JOURNEY) - 2}">
{svg}
<div class="jg-card" aria-live="polite">
<div class="jg-meta"><span class="jg-date"></span><span class="jg-kind"></span></div>
<h3 class="jg-title"></h3>
<p class="jg-text"></p>
<a class="jg-link" href="#" target="_blank" rel="noopener" hidden><i class="fa-brands fa-youtube"></i> <span></span></a>
<div class="jg-nav"><button class="jg-prev" aria-label="Previous point"><i class="fa-solid fa-chevron-left"></i></button><span class="jg-count"></span><button class="jg-next-btn" aria-label="Next point"><i class="fa-solid fa-chevron-right"></i></button><span class="jg-legend">{legend}</span></div>
</div>
<script type="application/json" class="jg-data">{json.dumps(data, ensure_ascii=False)}</script>
</div>"""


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
        ("University of Wisconsin–Madison", "Sep 2026 – May 2027 (expected)", "M.S., Industrial &amp; Systems Engineering · Advisor: Prof. Hantang Qin · GPA 3.91/4.0 · Visiting International Student, Industrial &amp; Systems Engineering, Sep 2025 – May 2026", []),
        ("Ajou University, Suwon, South Korea", "Mar 2023 – Aug 2026", "B.S., Industrial Engineering · Advisor: Prof. Jooyeon Lee · GPA 4.26/4.5 · Class rank 1/139", []),
    ]),
    ("Publications", [
        ("Federated Learning-Based Regression Framework to Predict Printed Line Width in Electrohydrodynamic Inkjet Printing", "2026",
         "P. Zhang, <b>J. Yun</b>, and H. Qin · <i>Manufacturing Letters</i> 49, NAMRC 54 · <a href=\"https://doi.org/10.1016/j.mfglet.2026.08.036\">DOI</a>", []),
        ("End-to-End Computer Vision Pipeline for Perforation Defect Detection and Classification in Industrial Imaging", "Jun 2026",
         "<b>J. Yun</b>, H. Ouidadi, K. Alharbi, P. Zhang, and H. Qin · IEOM Society International", []),
        ("Deep Learning-Based Perforation Defect Detection and Classification for Automated Industrial Inspection: An Industry Case Study", "Under review",
         "H. Ouidadi, K. Alharbi, P. Zhang, <b>J. Yun</b>, and H. Qin · NAMRC 55, 2027", []),
        ("An Online Vision-Language Monitoring and Advisory System for Micro- and Nano-Manufacturing", "Abstract submitted",
         "P. Zhang, H. Ouidadi, <b>J. Yun</b>, and H. Qin · IISE Annual Conference, 2027", []),
        ("Material-Aware Acoustic Monitoring for Density Prediction in Laser Powder Bed Fusion", "In preparation",
         "<b>J. Yun</b>, H. Ouidadi, Z. D'Amico, A. Wadhwa, and H. Qin", []),
    ]),
    ("Research Experience", [
        ("FEAP Lab, UW–Madison", "Sep 2026 – present", "Team Lead, Multimodal Process Monitoring for Metal AM · Advisor: Prof. Hantang Qin",
         ["Lead the FIRE MBSE TG3 acoustic team: audio and video monitoring of LPBF builds to predict per-sample ductility and yield strength (DOE FIRE project)",
          "Segmented 209 layers from 5 hours of build audio with acoustic equalization and NCC template matching, replacing approaches that produced 415–3,039 false layer boundaries",
          "Video laser-off detector that recovers 95 laser-off intervals from about 620k frames in about 2.5 minutes on a laptop",
          "Homography-based part map that recovers 331 of 353 build-plate sample positions (median error 1.05 px across 16 frames)",
          "Audio–video synchronization tool, used to split the build audio into part-level clips for 151 samples",
          "First acoustic baselines: laser power recovered at R² 0.96–0.97; a two-stage acoustic → process → density model reaches R² 0.63 vs. 0.33 for acoustic-only"]),
        ("Laboratory for Advanced Multiscale Manufacturing, Purdue University", "Jun – Aug 2026", "Research Intern · Advisor: Prof. Martin Jun",
         ["Acoustic monitoring for directed energy deposition: synced audio, video, and machine logs (0.17 s residual) and recovered a laser-linked 7–8.5 kHz burst over 45 laser-on edges (≈6σ)",
          "Targetless surround-view camera calibration with Miratek and Hyundai Translead: median roll error of 1.21–1.68° across 232 camera views; worst case cut from 26.8° to 19.2°"]),
        ("Department of Industrial &amp; Systems Engineering, UW–Madison", "Jan – May 2026", "Independent Study · Advisor: Prof. Kaibo Liu · Mentor: Ying Fu",
         ["Federated learning for bandwidth-constrained remaining-useful-life prediction: extended dynamic sensor selection with a LoRA-based learning channel on a GRU backbone and staleness-aware asynchronous aggregation",
          "Federated benchmarks on NASA C-MAPSS (FD001–FD004): FedAvg, FedProx, two-tier hierarchical FL, and a LoRA rank ablation"]),
        ("FEAP Lab, UW–Madison", "Sep 2025 – May 2026", "Research Assistant · Advisor: Prof. Hantang Qin",
         ["Federated learning for EHD inkjet printing: per-client XGBoost baselines for 8 printing systems (1,185 runs); the best single-client model (R² 0.983 at home) falls below zero R² on 4 of 8 clients",
          "Industrial surface defect detection: pseudo-labeler with 93.4% region localization, 900 of 25,000 images selected for labeling, and a Faster R-CNN detector at AP50 96.8% (3rd of 33 teams, IISE QCRE Data Challenge)"]),
        ("New Industrial Convergence R&amp;D Lab, Ajou University", "Mar 2023 – Aug 2025", "Undergraduate Research Intern · Advisor: Prof. Jooyeon Lee",
         ["Anomaly detection on solar-panel power-electronics telemetry with Korea Midland Power (KOMIPO) and Kernelog",
          "API-based data acquisition for solar-panel digital twins",
          "Led a microfluidic sweat-extraction patch with image-based pH sensing"]),
    ]),
    ("Honors &amp; Awards", [
        ("2nd Place, IEOM Senior Capstone Design Competition", "Jun 2026", "", []),
        ("3rd of 33 teams, IISE QCRE Data Challenge", "May 2026", "", []),
        ("Merit Scholarship, UW–Madison ISyE", "Sep 2025 – May 2026", "", []),
        ("1st Place, UW–Madison LikeLion Hackathon (Incident Copilot)", "Apr 2026", "", []),
        ("Finalist, UW–Madison Cursor Hackathon (Polaris)", "Apr 2026", "", []),
        ("4th Place, Plexus Challenge, UW–Madison College of Engineering Makerthon", "Sep 2025", "", []),
        ("Ajou University scholarships (about $20,000 total)", "Mar 2023 – Sep 2025", "", []),
        ("2nd Place, Field-based Technical Problem Solving Project (MOTIR, South Korea)", "Nov 2024", "", []),
        ("3rd Place, Seongnam City Public Data Analysis Idea Contest", "Jul 2024", "", []),
        ("Guwon Scholarship, South Korea (top 4%)", "Sep 2023 – Jul 2024", "", []),
        ("1st Place, 10th Ajou Hidden Champion Contest", "Aug 2023", "", []),
    ]),
    ("Teaching", [
        ("Reader/Grader, ISyE 320: Simulation and Probabilistic Modeling", "Sep 2026 – present", "UW–Madison · Prof. Qiaomin Xie · sole grader for 80+ students", []),
        ("Teaching Assistant, KIAT Data Analytics Program", "Jun – Aug 2026", "Purdue · Prof. Martin Jun · Python labs for 90+ students across 20 sessions", []),
        ("Teaching Assistant, Future Industrial Revolution and Technology Start-Up", "Jul 2025", "Ajou University · Prof. Jinam Wang · final presentation event for 50+ students", []),
    ]),
    ("Entrepreneurship", [
        ("Co-Founder &amp; COO, RTOS (Real to Sim)", "Oct 2026 – present", "Robotics-deployment startup. Built the industrial-engineering decision engine (time study, line balancing, human–robot allocation, simulation screening) that narrowed 1,219 robot-cell designs to 3 options in 42 s", []),
        ("Co-Technical Lead, NSF I-Corps Quantum+X", "Sep – Oct 2026", "Interviews with quantum-industry leaders on how quantum technology could support a RAG-based LLM for fusion research", []),
        ("Co-Entrepreneurial Lead, NSF I-Corps BOOST, Great Lakes Regional Hub", "Jun – Aug 2026", "Customer discovery with nuclear-industry practitioners on how operational knowledge is captured and passed on. 50+ interviews across the two programs.", []),
    ]),
    ("Projects", [
        ("Enveda CASMI 2026 (Kaggle), molecule ID from mass spectra", "Sep 2026 – present", "MS/MS-to-structure retrieval pipeline; owned the team's DreaMS branch · 5,300+ teams", []),
        ("Polaris · Finalist, UW–Madison Cursor Hackathon", "Mar – Apr 2026", "Literature-grounded knowledge graphs from OpenAlex retrieval and Gemini extraction", []),
        ("Incident Copilot · 1st Place, UW–Madison LikeLion Hackathon", "Apr 2026", "AI incident-response console with human-in-the-loop safety gates, built in one day", []),
        ("OraQ: AI-Based Oral Cancer Screening", "Jan – Apr 2026", "Oral-image dataset and the full FastAPI backend for a mobile screening service", []),
        ("Raspberry Pi PCB Defect Detector · 4th Place, Plexus Challenge", "Sep 2025", "Component-reference matching for missing or misplaced parts", []),
        ("Aircraft Engine Fault Detection (PHM 2024 data)", "Sep – Dec 2024", "X̄-R and X̄-S control charts and a random forest model", []),
    ]),
    ("Leadership &amp; Service", [
        ("Public Relations Manager and Data Science Team Member, LikeLion US at UW–Madison", "Jan 2026 – present", "", []),
        ("Notetaker, McBurney Disability Resource Center, UW–Madison", "Sep 2025 – May 2026", "", []),
        ("Vice President (prev. Treasurer), WAI Career Organization, Ajou IE", "Sep 2023 – Aug 2024", "Organized career talks with industry professionals and alumni for 100+ students", []),
    ]),
    ("Skills", [
        ("Programming", "", "Python, R, C++, MATLAB, C#", []),
        ("Frameworks", "", "PyTorch, TensorFlow, Detectron2, OpenCV, scikit-learn, pandas, Matplotlib", []),
        ("Machine learning", "", "CNNs (YOLO, Faster R-CNN), RNN/LSTM/GRU, encoder–decoder models, LoRA, XGBoost, LightGBM", []),
        ("Optimization", "", "MILP and CP-SAT (OR-Tools), SMAA, discrete-event simulation (SimPy, Arena)", []),
        ("Signal processing", "", "FFT, STFT and spectrograms, acoustic equalization, template matching (NCC)", []),
        ("Tools", "", "Git, CMake, FastAPI, QGIS, Unity", []),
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
    return f"""<div class="social-icons">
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
    left = social(p) if active == "About" else (
        f'<a class="navbar-brand" href="{p}"><span class="first">{SITE["first"]}</span> {SITE["last"]}</a>'
    )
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
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect width=%22100%22 height=%22100%22 rx=%2218%22 fill=%22%23c5050c%22/><text x=%2250%22 y=%2268%22 font-size=%2252%22 text-anchor=%22middle%22 fill=%22white%22 font-family=%22Arial%22 font-weight=%22bold%22>JY</text></svg>">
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


def news_table(items):
    rows = "\n".join(f"<tr><th>{d}</th><td>{t}</td></tr>" for d, t in items)
    return f'<table class="news-table">{rows}</table>'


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
        links.append(f'<button data-toggle="abs-{pub["key"]}">Abs</button>')
    for label, href in pub["links"]:
        h = href if href.startswith("http") else p + href
        links.append(f'<a href="{h}">{label}</a>')
    if pub["bibtex"]:
        links.append(f'<button data-toggle="bib-{pub["key"]}">Bib</button>')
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
<h1 class="post-title"><span class="first">{SITE['first']}</span> {SITE['last']}</h1>
<p class="post-description">Junghyun Yun · M.S. student, Industrial &amp; Systems Engineering, UW–Madison</p>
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
<p class="post-description">Click a point or use the arrows.</p>
{journey_html()}

<h2 class="section-title">Skills</h2>
{skills_html()}

<h2 class="section-title">Selected coursework</h2>
{skills_html(COURSEWORK)}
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
<p class="post-description">{r['sub']}</p>
</div>
<p class="project-meta">{r['meta']}</p>
<div class="content">{r['body']}</div>
<a class="back-link" href="../">All projects</a>
"""
        write(f"projects/{r['slug']}/index.html", page(r["title"], "Projects", pp, body, r["blurb"], path=f"projects/{r['slug']}/"))


def build_news():
    p = "../"
    # Links inside news items are written relative to the site root.
    items = [(d, t.replace('href="projects/', f'href="{p}projects/').replace('href="publications/', f'href="{p}publications/')) for d, t in NEWS]
    body = f"""
<div class="post-header"><h1 class="post-title">News</h1></div>
{news_table(items)}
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
