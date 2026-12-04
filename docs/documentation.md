# Cost-Effectiveness Analysis of Multi-Cancer Early Detection (MCED)


## Quick Summary

This project develops a modular Python-based cohort simulation
to investigate how baseline cancer risk influences the
cost-effectiveness of MCED screening.

### Key Results

| Outcome | Result |
|---|---:|
| Incremental cost per person | $7,202.36 |
| Incremental LY | 0.1453 |
| Incremental QALY | 0.1113 |
| Base-case ICER | $64,697.67/QALY |
| Cost-neutral risk multiplier | 2.0845 |
| Reported tests passed | 43/43 |

Under the current model assumptions, higher baseline cancer
incidence improves MCED cost-effectiveness, suggesting
potential economic value in targeted screening.

## Table of Contents

- [1. Introduction](#1-introduction)
- [2. Usual Care Model](#2-usual-care-model)
- [3. MCED Screening Model](#3-mced-screening-model)
- [4. Economic Evaluation](#4-economic-evaluation)
- [5. Health Outcomes](#5-health-outcomes)
- [6. Cost-effectiveness Analysis](#6-cost-effectiveness-analysis)
- [7. Baseline Cancer Risk Analysis](#7-baseline-cancer-risk-analysis)
- [8. Model Validation and Testing](#8-model-validation-and-testing)
- [9. Installation and Usage](#9-installation-and-usage)
- [10. References](#10-references)


## 1. Introduction

### 1.1 Background

Cancer is a major cause of mortality, and many cancers are diagnosed at advanced stages when treatment is less effective and potentially more expensive. Conventional cancer screening programs target individual cancer types, leaving many cancers without established screening options.

Multi-cancer early detection (MCED) tests offer a potential approach to detecting multiple cancer types through a single screening test. Earlier detection may improve survival and reduce treatment costs by shifting cancer diagnoses toward earlier stages. However, the additional costs of screening, diagnostic procedures, and overdiagnosis must also be considered.

### 1.2 Project Objectives

This project develops a Python-based cohort model to evaluate the cost-effectiveness of multi-cancer early detection (MCED) screening combined with usual care.

The primary objectives are:

- Reconstruct the base-case cost-effectiveness model described by Kansal et al. (2024) using published data and transparent computational approximations.
- Evaluate the impact of MCED screening on cancer diagnosis timing, stage distribution, and overdiagnosis.
- Estimate screening costs, diagnostic workup costs, and cancer treatment expenditures.
- Quantify health outcomes using life years (LY) and quality-adjusted life years (QALYs).
- Evaluate the cost-effectiveness of MCED screening using the incremental cost-effectiveness ratio (ICER).
- Investigate how baseline cancer risk influences the cost-effectiveness of MCED screening.

The model compares two strategies:

1. **Usual Care (UC):** Existing cancer screening and clinical diagnostic practices.
2. **MCED + Usual Care (MCED + UC):** Annual MCED screening between ages 50 and 79 in addition to usual care.

The project first establishes a base-case model and subsequently extends the framework to evaluate different baseline cancer risk scenarios.

### 1.3 Model Framework

The model is implemented as a modular cohort-based simulation using annual cycles and expected population counts.

The computational framework consists of five interconnected components:

1. **Usual care model:** Estimates baseline cancer diagnoses, stage distributions, and undiagnosed population dynamics.
2. **MCED screening model:** Redistributes cancer diagnoses across earlier stages and ages, estimates overdiagnosis, and identifies expected MCED detections.
3. **Economic evaluation:** Estimates discounted screening, diagnostic workup, and cancer treatment costs.
4. **Health outcome model:** Estimates discounted life years and quality-adjusted life years using survival and utility parameters.
5. **Cost-effectiveness analysis:** Combines incremental costs and health outcomes to calculate the ICER.

The modular structure allows individual model components to be evaluated independently and provides a foundation for investigating different baseline cancer risk scenarios.

## 2. Usual Care Model

### 2.1 Model Overview

The usual care model establishes the baseline cancer incidence and stage distribution without additional MCED screening.

The model follows a hypothetical cohort of 100,000 individuals starting at age 50 using annual cycles. During each cycle, individuals may remain alive and undiagnosed, receive a cancer diagnosis, or die before receiving a cancer diagnosis.

### 2.2 Input Data

The usual care model uses two primary input datasets:

| Dataset | Description | Source |
|---|---|---|
| `incidence.csv` | Age-specific, cancer-specific, and stage-specific cancer incidence rates | Kansal et al. (2024), Supplementary Table 7 |
| `mortality.csv` | Age-specific background mortality probabilities | US general population life table |

The incidence dataset contains age-specific and stage-specific cancer incidence rates for 19 modeled cancer categories.

Cancer incidence rates are expressed as cases per 100,000 person-years. The original five-year age groups are retained, and individuals within the same age group are assigned the same incidence rates.

The mortality dataset contains annual age-specific mortality probabilities.

The current implementation approximates background mortality using general population mortality probabilities rather than mortality probabilities specifically estimated for cancer-free individuals.

### 2.3 Model Assumptions

- The initial cohort consists of 100,000 individuals aged 50.
- The model uses annual cycles.
- The current simulation horizon ends at age 100.
- Cancer incidence depends on age, cancer type, and cancer stage.
- Individuals leave the undiagnosed cohort after cancer diagnosis or death.
- The model tracks expected population counts rather than simulating individual patients.
- Existing cancer screening and clinical diagnostic practices are implicitly represented by the observed incidence data.

### 2.4 Cancer Incidence

The expected number of cancer diagnoses depends on the undiagnosed population size and the corresponding cancer incidence rates.

For age $a$, cancer type $c$, and cancer stage $s$, the expected number of diagnoses is calculated as:

$$D_{a,c,s}=N_a\frac{I_{a,c,s}}{100000}$$

where:

- $N_a$ is the alive and undiagnosed population at the beginning of age $a$.
- $I_{a,c,s}$ is the age-specific, cancer-specific, and stage-specific incidence rate per 100,000 person-years.
- $D_{a,c,s}$ is the expected number of cancer diagnoses.

The total annual cancer diagnoses are:

$$D_a=\sum_c\sum_{s=1}^{4}D_{a,c,s}$$

Incidence rates remain constant within each five-year age group, while the undiagnosed population is updated annually.

Because the model tracks expected population counts rather than individual patients, the estimated numbers of cancer diagnoses may be fractional.

### 2.5 Background Mortality

Background mortality represents deaths occurring among individuals who have not received a cancer diagnosis.

The expected number of background deaths during each annual cycle is calculated as:

$$M_a=N_aq_a$$

where:

- $N_a$ is the alive and undiagnosed population at the beginning of age $a$.
- $q_a$ is the annual background mortality probability at age $a$.
- $M_a$ is the expected number of deaths before cancer diagnosis.

The mortality probabilities increase with age according to the general population life table.

The current implementation calculates cancer diagnoses and background deaths separately using the same beginning-of-cycle population. This represents a simplified approximation of competing diagnosis and mortality events.

Mortality following cancer diagnosis is modeled separately using the survival model described in Section 4.6.

### 2.6 Population Update

After calculating annual cancer diagnoses and background deaths, the undiagnosed population is updated as:

$$N_{a+1}=N_a-D_a-M_a$$

The remaining population enters the next annual simulation cycle.

The population accounting relationship is:

$$N_0=\sum_a D_a+\sum_a M_a+N_{\mathrm{remaining}}$$

where $N_0$ is the initial cohort size and $N_{\mathrm{remaining}}$ is the undiagnosed population remaining at the end of the simulation horizon.

Individuals who receive a cancer diagnosis leave the undiagnosed cohort but may remain alive for subsequent years.

Therefore, the undiagnosed population should not be interpreted as the total surviving population.

The annual population estimates and cancer diagnosis records are subsequently used as inputs for the MCED screening model, economic evaluation, and health outcome model.

### 2.7 Simulation Results and Discussion

The usual care model was initialized with a cohort of 100,000 individuals aged 50. The simulation was conducted using annual cycles from age 50 through age 99.

#### Population Dynamics

![Undiagnosed population by age](figures/uc_population.png)

*Figure 1. Changes in the alive and undiagnosed population by age under usual care.*

The undiagnosed population gradually decreases as individuals receive cancer diagnoses or die before diagnosis. Approximately 87,000 individuals remain in the undiagnosed cohort at age 60, decreasing to 66,000 at age 70, 39,000 at age 80, and 13,000 at age 90.

The remaining population represents individuals who are still alive and have not received a cancer diagnosis. These population counts are subsequently used to estimate screening eligibility and screening costs.

#### Annual Cancer Diagnoses and Background Deaths

![Annual cancer diagnoses and background deaths](figures/uc_incidence.png)

*Figure 2. Expected annual cancer diagnoses and background deaths under usual care.*

Annual cancer diagnoses initially increase with age, reaching approximately 1,350 cases at age 65. After age 70, the number of annual diagnoses generally decreases as the remaining undiagnosed population becomes smaller.

The stepwise pattern in cancer diagnoses results from the use of five-year age groups in the incidence data. Within each age group, incidence rates remain constant while the undiagnosed population decreases annually.

Background deaths exceed cancer diagnoses at approximately age 71 and peak at around 2,080 deaths at age 86. At older ages, both annual cancer diagnoses and background deaths decrease due to the substantial reduction in the remaining population.

#### Cumulative Cancer Stage Distribution

![Lifetime cancer stage distribution](figures/uc_stage_distribution.png)

*Figure 3. Distribution of cumulative cancer diagnoses by stage under usual care.*

The simulation produces approximately 37,539 cancer diagnoses, representing 37.54% of the initial cohort.

| Cancer Stage | Expected Diagnoses | Percentage |
|---|---:|---:|
| Stage I | 12,722.34 | 33.9% |
| Stage II | 11,240.20 | 29.9% |
| Stage III | 5,747.60 | 15.3% |
| Stage IV | 7,828.39 | 20.9% |
| **Total** | **37,538.53** | **100%** |

Approximately 63.8% of cancer diagnoses occur at early stages (I and II), while 36.2% occur at late stages (III and IV).

Despite existing usual care practices, approximately one in five cancer diagnoses occurs at Stage IV. This highlights the potential opportunity for additional early detection strategies to reduce late-stage cancer diagnoses.

These results establish the baseline population dynamics, diagnosis timing, and cancer stage distribution for evaluating the impact of MCED screening.

### 2.8 Implementation Limitations

The usual care model incorporates several simplifying assumptions.

| Model Component | Implementation Limitation |
|---|---|
| Cohort representation | The model tracks expected population counts rather than individual patient histories. |
| Cancer incidence | Incidence rates remain constant within five-year age groups. |
| Background mortality | General population mortality probabilities approximate mortality among undiagnosed individuals. |
| Competing events | Cancer diagnoses and background deaths are calculated separately from the beginning-of-cycle population. |
| Cancer history | Individuals leave the undiagnosed cohort following their first modeled cancer diagnosis. Subsequent primary cancer diagnoses are not explicitly modeled. |
| Population heterogeneity | Individual demographic, behavioral, and genetic risk factors are not explicitly modeled in the base case. |
| Simulation horizon | The simulation is truncated at age 100 rather than continuing until all individuals have died. |
| Conventional screening | Existing screening and clinical diagnostic practices are implicitly represented by observed cancer incidence data. |

Despite these limitations, the usual care model establishes a consistent baseline for evaluating the modeled effects of additional MCED screening.

## 3. MCED Screening Model

### 3.1 Model Overview

The multi-cancer early detection (MCED) model extends the usual care model by introducing annual MCED screening between ages 50 and 79.

Instead of generating a new set of cancer cases, the model redistributes cancer diagnoses generated under usual care across earlier stages and diagnosis ages.

The MCED model consists of six major components:

- **Stage shift:** Redistribution of cancer diagnoses toward earlier stages.
- **Time shift:** Advancement of cancer diagnosis based on cancer-specific dwell times.
- **Overdiagnosis:** Detection of cancers that would otherwise remain undiagnosed before death.
- **Population tracking:** Updating the alive and undiagnosed population following earlier cancer detection.
- **Interception modeling:** Estimation of MCED detection probabilities using stage-specific sensitivity and dwell times.
- **True-positive estimation:** Estimation of MCED-detected cancers, including cases without an observed stage or time shift.

The resulting cancer diagnosis records, population estimates, and detection counts provide the foundation for the subsequent economic evaluation.

### 3.2 Input Data

In addition to the incidence and mortality datasets introduced in Section 2.2, the MCED model and its associated screening evaluation use the following datasets:

| Dataset | Description |
|---|---|
| `stage_shift.csv` | Cancer-specific probabilities of shifting from the original diagnosis stage to an earlier or equivalent stage |
| `dwell_time.csv` | Cancer-specific and stage-specific mean dwell times under different cancer progression scenarios |
| `sensitivity.csv` | Cancer-specific and stage-specific MCED detection sensitivities |
| `usual_care_screening.csv` | Screening costs, compliance-adjusted screening frequencies, specificities, and population eligibility fractions |

#### Stage-shift Data

The stage-shift probabilities are obtained from Kansal et al. (2024). Each probability represents the proportion of cancer cases diagnosed at a particular stage under MCED combined with usual care, conditional on the original diagnosis stage under usual care.

The probabilities already incorporate a screening adherence rate of 90%.

#### Dwell-time Data

Dwell time represents the duration that cancer remains in a particular stage before progression.

The `dwell_time.csv` dataset contains mean dwell times, expressed in years, under two cancer progression scenarios:

- Base-case progression
- Fast progression

The current simulation uses the base-case scenario.

#### MCED Sensitivity Data

The `sensitivity.csv` dataset contains stage-specific MCED detection sensitivities for the 19 modeled cancer categories, obtained from Supplementary Table 4 of Kansal et al. (2024).

These sensitivities represent the probabilities of detecting cancer signals at different stages and are used in the interception model to estimate MCED detection pathways.

Since the published stage-shift probabilities already incorporate test performance and screening adherence, sensitivity is not applied again during the original stage redistribution process.

#### Usual Care Screening Data

The screening dataset contains the following parameters:

| Cancer Type | Cost ($) | Compliance × Frequency | Specificity | Eligible Fraction |
|---|---:|---:|---:|---:|
| Lung | 635 | 0.039 | 0.872 | 1.0 |
| Colorectal | 1,191 | 0.226 | 0.870 | 1.0 |
| Breast (HR-negative) | 420 | 0.776 | 0.890 | 0.5 |
| Prostate | 88 | 0.198 | 0.910 | 0.5 |
| Cervix | 68 | 0.266 | 0.850 | 0.5 |

The screening costs, compliance-adjusted frequencies, and specificities are obtained from Supplementary Table 3 of Kansal et al. (2024).

The `eligible_fraction` parameter is introduced in our implementation to approximate the proportion of individuals eligible for each screening procedure.

Assuming an equal distribution of males and females, a fraction of 0.5 is assigned to breast, prostate, and cervical cancer screening.

For lung and colorectal cancer screening, a fraction of 1.0 indicates that no additional eligibility adjustment is applied to the reported screening frequencies. It does not imply that every individual meets the clinical screening criteria.

These eligibility fractions are simplified modeling assumptions rather than directly reported parameters from the reference study.

This dataset is used for screening costs and false-positive estimation in Chapter 4 rather than directly redistributing cancer diagnoses.

#### Simulation Parameters

| Parameter | Value |
|---|---:|
| Initial cohort size | 100,000 |
| Simulation start age | 50 |
| Simulation end age | 100 |
| Annual cycle length | 1 year |
| MCED screening end age | 79 |
| Usual care screening end age | 85 |
| MCED screening adherence | 90% |
| Undiagnosed cancer prevalence among background deaths | 5% |
| Time-shift samples per transition | 10,000 |
| Random seed | 15 |

The simulation follows annual cycles from age 50 through age 99. The sample size and random seed are implementation settings used to construct reproducible empirical time-shift distributions.

### 3.3 Stage Shift

Stage shift represents the change in cancer stage at diagnosis resulting from MCED screening.

Let:

- $a$ denote the original clinical diagnosis age.
- $c$ denote the cancer type.
- $i$ denote the original diagnosis stage under usual care.
- $j$ denote the revised diagnosis stage under MCED combined with usual care.
- $P_{c,i,j}$ denote the corresponding stage-shift probability.

The expected number of cases redistributed to stage $j$ is calculated as:

$$D^{shift}_{a,c,i,j}=D^{UC}_{a,c,i}P_{c,i,j}$$

where $j \leq i$.

![Lung cancer stage-shift matrix](figures/mced_stage_shift.png)

*Figure 4. Stage-shift probability matrix for lung cancer.*

The matrix illustrates the redistribution of lung cancer diagnoses under MCED screening. Columns represent the original diagnosis stages under usual care, while rows represent the revised diagnosis stages.

For lung cancers originally diagnosed at Stage IV, the model assigns 17% to Stage I, 38% to Stage II, 14% to Stage III, and 30% to Stage IV before applying screening age restrictions.

The zero probabilities below the diagonal indicate that MCED screening does not shift cancer diagnoses toward more advanced stages.

Since the stage-shift probabilities already account for 90% screening adherence, no additional adherence or sensitivity adjustment is applied during stage redistribution.

The original probabilities are retained without normalization. Consequently, rounding in the input probabilities may introduce small differences in the total number of cancer diagnoses between the two strategies. For example, the probabilities in the final column of Figure 4 sum to 0.99 rather than 1.00.

### 3.4 Time Shift

Time shift represents the amount of time by which cancer diagnosis is advanced through MCED screening.

The model uses cancer-specific and stage-specific mean dwell times to estimate the distribution of earlier diagnosis times.

#### Dwell-time Distribution

For cancer type $c$ and stage $s$, dwell time is modeled as an exponential random variable:

$$X_{c,s}\sim\mathrm{Exp}\left(\frac{1}{d_{c,s}}\right)$$

where $d_{c,s}$ is the mean dwell time.

For a transition from the original stage $i$ to an earlier stage $j$, the current implementation estimates the total time shift by summing independent exponential random variables:

$$T_{c,i,j}=\sum_{s=j}^{i-1}X_{c,s}$$

For example, the time shift from Stage IV to Stage II is estimated by combining the dwell times of Stages II and III.

For each cancer type and earlier-stage transition, 10,000 random samples are generated to construct an empirical time-shift distribution.

Continuous time shifts are converted into integer annual intervals. The probability of advancing diagnosis by $k$ annual cycles is estimated as:

$$Q_{c,i,j,k}=P(k\leq T_{c,i,j}<k+1)$$

![Time-shift distributions](figures/mced_time_shift.png)

*Figure 5. Estimated time-shift distributions for lung cancer originally diagnosed at Stage IV.*

The estimated time-shift distributions differ substantially across stage transitions.

For the transition from Stage IV to Stage III, approximately 86% of cases fall within the zero-year interval, corresponding to a continuous time shift of less than one year.

For the transition from Stage IV to Stage II, approximately 40% of cases fall within the zero-year interval, while approximately 35% are shifted by one annual cycle.

The transition from Stage IV to Stage I produces a broader, right-skewed distribution, with the highest probabilities occurring at one and two years of earlier diagnosis.

These differences arise because transitions across multiple cancer stages involve the accumulation of multiple dwell times. Larger stage shifts therefore generally correspond to longer lead times under the model assumptions.

The long right tail reflects the unbounded nature of exponential distributions.

A zero-year time shift does not necessarily indicate that no earlier detection occurred. Instead, a continuous time shift of less than one year is assigned to the same annual simulation cycle.

#### Diagnosis Redistribution

The stage-shift and time-shift probabilities are combined to redistribute cancer diagnoses:

$$D^{MCED}_{a,c,i,j,k}=D^{UC}_{a,c,i}P_{c,i,j}Q_{c,i,j,k}$$

Before applying screening age restrictions, the revised diagnosis age is:

$$a^{MCED}=a-k$$

To reduce computational redundancy, time-shift distributions are precomputed and reused for ordinary cancer diagnoses and overdiagnosed cases.

#### Screening Age Restrictions

The model incorporates the MCED screening age range of 50–79 years.

- If the revised diagnosis age is below 50, diagnosis is assigned to age 50, and the cancer stage is adjusted according to the available time shift and mean dwell times.
- If the revised diagnosis age exceeds 79, the original diagnosis age and cancer stage are retained.
- If the original and revised cancer stages are identical, the time shift is assumed to be zero.

Cancer cases originally diagnosed after age 79 may still be shifted to an earlier age if their revised diagnosis age falls within the eligible screening period.

The selection of dwell-time intervals, independence of sampled dwell times, integer discretization, and boundary adjustment rules are implementation approximations.

### 3.5 Overdiagnosis

Overdiagnosis refers to the detection of cancers that would not have been clinically diagnosed during an individual's remaining lifetime.

Following the reference model, we assume that 5% of individuals who die before receiving a cancer diagnosis have an undiagnosed cancer.

The expected number of potential undiagnosed cancer cases at age $a$ is:

$$U_a=0.05M_a$$

where $M_a$ represents background deaths among the undiagnosed population.

These potential cases are distributed across cancer types and stages according to their age-specific incidence proportions:

$$U_{a,c,s}=U_a\frac{I_{a,c,s}}{\sum_{c'}\sum_{s'}I_{a,c',s'}}$$

where $I_{a,c,s}$ is the age-specific incidence rate for cancer type $c$ and stage $s$.

The stage-shift and time-shift distributions are subsequently applied to estimate the number of cancers that can be detected before the original death age.

In the current annual-cycle implementation, a case is classified as overdiagnosed if its revised diagnosis age is earlier than its original death age and falls within the MCED screening age range.

Overdiagnosed cases are stored separately from ordinary cancer diagnoses because they have different implications for the economic evaluation:

- Additional cancer treatment costs.
- Potential reductions in quality of life.
- No additional survival benefit under the model assumptions.

This implementation does not capture overdiagnosed cancers detected within the same annual cycle as death.

### 3.6 Population Tracking

Earlier cancer diagnosis changes the number of individuals remaining in the alive and undiagnosed population.

Under MCED screening, individuals leave the undiagnosed cohort at their revised diagnosis ages rather than their original clinical diagnosis ages.

The annual population update is calculated as:

$$N_{a+1}^{MCED}=N_a^{MCED}-D_a^{MCED}-O_a-M_a^{MCED}$$

where:

- $N_a^{MCED}$ is the alive and undiagnosed population at the beginning of age $a$.
- $D_a^{MCED}$ is the number of ordinary cancer diagnoses.
- $O_a$ is the number of overdiagnosed cancer cases.
- $M_a^{MCED}$ is the adjusted number of background deaths.

To prevent double counting, individuals who have already been overdiagnosed are removed from the background death counts at their original death ages.

The current implementation redistributes the original usual care diagnosis and background death events rather than independently simulating a new population.

The resulting population estimates are used to calculate screening costs and other screening-related outcomes.

Population conservation is checked by comparing the initial cohort size with the sum of ordinary cancer diagnoses, overdiagnosed cases, adjusted background deaths, and the remaining undiagnosed population.

The undiagnosed population should not be confused with the total surviving population. Individuals who receive a cancer diagnosis leave the undiagnosed cohort but may remain alive for subsequent years.

Post-diagnosis survival is modeled separately in the economic and health outcome analyses.

### 3.7 Interception Model

The published stage-shift matrices describe changes in cancer stage at diagnosis but do not explicitly distinguish cancers detected by MCED without a stage change from cancers diagnosed through usual care.

To address this limitation, an interception model based on Hubbell et al. (2021) is implemented in `interception.py`.

The model uses cancer-specific detection sensitivities, mean dwell times, and screening intervals to estimate the probability of detecting cancer at each stage.

#### Slip Rate

Cancer may progress to a more advanced stage between consecutive screening rounds. The probability of missing a screening opportunity is referred to as the slip rate.

Assuming exponentially distributed dwell times, the slip rate is calculated as:

$$Slip(d,\Delta)=\frac{1}{\Delta}\int_0^\Delta\left(1-e^{-t/d}\right)dt$$

which simplifies to:

$$Slip(d,\Delta)=1-\frac{d}{\Delta}\left(1-e^{-\Delta/d}\right)$$

where:

- $d$ is the mean dwell time.
- $\Delta$ is the screening interval, which is one year in the base-case simulation.

The complementary probability represents the opportunity to intercept a detectable cancer during the corresponding stage:

$$P_{\mathrm{intercept}}=1-Slip(d,\Delta)$$

A longer dwell time provides more opportunities for cancer detection, whereas a shorter dwell time increases the probability of progression between screening rounds.

The mean dwell time at the original clinical diagnosis stage is reduced by half, following the interception algorithm.

#### Stage-specific Detection

The interception algorithm distinguishes newly detectable cancers from cancers that were detectable but missed during previous stages.

Let $Se_{c,s}$ denote the detection sensitivity for cancer type $c$ at stage $s$.

The newly detectable proportion is:

$$\Delta Se_{c,s}=Se_{c,s}-Se_{c,s-1}$$

with:

$$Se_{c,0}=0$$

For a fixed original clinical diagnosis stage, the total detectable proportion available at stage $s$ is:

$$B_{c,s}=\Delta Se_{c,s}+M_{c,s-1}$$

where $M_{c,s-1}$ represents detectable cancers missed during the preceding stage, with $M_{c,0}=0$.

The proportion detected by MCED at stage $s$ is:

$$p_{c,s}=B_{c,s}(1-Slip_{c,s})$$

The remaining detectable proportion is:

$$M_{c,s}=B_{c,s}Slip_{c,s}$$

This process continues until the original clinical diagnosis stage $i$ is reached.

All remaining undetected cases are assigned to usual care diagnosis:

$$p_{c,i}^{UC}=1-Se_{c,i}+M_{c,i}$$

The resulting probabilities satisfy:

$$\sum_{s=1}^{i}p_{c,s}+p_{c,i}^{UC}=1$$

#### Example: Lung Cancer Interception

The interception algorithm was evaluated using lung cancer sensitivity and base-case dwell-time parameters.

The following results represent theoretical detection probabilities before applying screening adherence and age restrictions.

| Original Clinical Stage | Earlier-stage MCED | Same-stage MCED | UC Detected |
|---|---:|---:|---:|
| Stage I | 0.00% | 13.91% | 86.09% |
| Stage II | 17.31% | 27.10% | 55.59% |
| Stage III | 56.94% | 8.36% | 34.70% |
| Stage IV | 71.67% | 5.73% | 22.61% |

Small differences in row totals arise from rounding.

These results demonstrate that MCED detection does not necessarily produce a stage shift. For example, among lung cancers originally diagnosed at Stage II, approximately 27.1% are estimated to be detected by MCED while remaining at Stage II under full screening participation.

These same-stage detections cannot be identified directly from the published stage-shift matrices.

#### Integration with the Existing MCED Model

The interception model does not replace the published stage-shift matrices used in Section 3.3.

Instead, its results are used to estimate MCED detection probabilities among cases that do not undergo an observed stage or time shift.

This hybrid approach preserves the original stage redistribution while extending the model to estimate MCED true-positive detections.

It is an implementation approximation rather than an exact reconstruction of the detection pathways used in the reference economic model.

### 3.8 MCED True-positive Estimation

MCED true-positive detections include cancers detected by MCED regardless of whether their diagnosis stage or annual diagnosis cycle changes.

#### Same-stage Detection Probability

The interception model estimates the probability of MCED detection at each stage under full screening participation.

To incorporate screening adherence, the conditional probability of MCED detection among cases without a stage shift is approximated as:

$$R_{c,i}=
\frac{A p_{c,i}^{\mathrm{same}}}
{1-A\sum_{j\lt i}p_{c,i,j}}$$

where:

- $A=0.90$ is the assumed screening adherence.
- $i$ is the original clinical diagnosis stage.
- $p_{c,i}^{same}$ is the interception probability at the original clinical diagnosis stage.
- $p_{c,i,j}$ is the interception probability at an earlier stage $j$.
- $R_{c,i}$ is the estimated conditional probability of same-stage MCED detection.

This conditional probability is used to distinguish estimated MCED detections from usual care diagnoses among otherwise unchanged cancer cases.

The calculation approximates adherence through population-level weighting rather than independently modeling participation in each annual screening round.

#### Identification of True-positive Cases

The model estimates MCED true-positive detections using three mutually exclusive components:

1. Ordinary cancer cases with an observed stage or time shift within the MCED screening age range.
2. Estimated MCED detections among ordinary cancer cases without an observed stage or time shift.
3. Overdiagnosed cancer cases detected through MCED screening.

For ordinary cancer cases without an observed stage or time shift, the expected number of MCED detections is calculated as:

$$TP^{unchanged}_{a,c,i}=D^{unchanged}_{a,c,i}R_{c,i}$$

The total number of estimated MCED true positives is:

$$TP^{MCED}=TP^{shifted}+TP^{unchanged}+TP^{overdiagnosed}$$

Only diagnoses occurring within the MCED screening age range of 50–79 are included.

The implementation stores true-positive counts by diagnosis age and cancer type, allowing subsequent calculation of incorrect cancer signal origin events, associated diagnostic workup costs, and health-related outcomes.

### 3.9 Simulation Results and Discussion

The MCED model was evaluated using the same initial cohort of 100,000 individuals as the usual care model. Annual MCED screening was introduced between ages 50 and 79.

#### Annual Cancer Diagnoses

![Annual cancer diagnoses by strategy](figures/mced_annual_diagnoses.png)

*Figure 6. Expected annual ordinary cancer diagnoses under usual care and MCED combined with usual care.*

At age 50, the number of cancer diagnoses increases from approximately 630 under usual care to 970 with MCED screening.

This initial increase results from the detection of cancers that would otherwise be diagnosed in subsequent years, including cases reassigned to the first simulation cycle by the screening age restriction.

Between ages 51 and 79, the two strategies exhibit broadly similar patterns.

During repeated screening rounds, cases shifted from future years partly compensate for cases that have already been detected in previous years. These opposing effects explain why annual diagnosis counts remain relatively similar despite changes in diagnosis timing.

A noticeable reduction in MCED-group diagnoses occurs at age 80, immediately after the screening period ends. This reflects the earlier detection of some cancers that would otherwise have been diagnosed at older ages.

The two curves gradually converge at advanced ages as the influence of earlier screening diminishes.

These results demonstrate that MCED screening primarily changes the timing of cancer diagnosis rather than preventing cancer development.

#### Cancer Stage Distribution

![Cancer stage distribution by strategy](figures/mced_stage_distribution.png)

*Figure 7. Cumulative ordinary cancer diagnoses by stage under the two screening strategies.*

| Cancer Stage | Usual Care | MCED + UC | Relative Change |
|---|---:|---:|---:|
| Stage I | 12,722.34 | 15,808.93 | +24.26% |
| Stage II | 11,240.20 | 13,315.74 | +18.47% |
| Stage III | 5,747.60 | 4,505.70 | −21.61% |
| Stage IV | 7,828.39 | 3,850.88 | −50.81% |
| **Total** | **37,538.53** | **37,481.25** | **−0.15%** |

The introduction of MCED screening substantially changes the distribution of cancer stages at diagnosis.

Stage I and Stage II diagnoses increase by approximately 24.3% and 18.5%, respectively. In contrast, Stage III and Stage IV diagnoses decrease by approximately 21.6% and 50.8%.

The proportion of early-stage diagnoses increases from 63.8% under usual care to 77.7% with MCED screening.

| Diagnosis Category | Usual Care | MCED + UC |
|---|---:|---:|
| Early-stage diagnoses (I–II) | 63.8% | 77.7% |
| Late-stage diagnoses (III–IV) | 36.2% | 22.3% |

Overall, approximately 6,858 cancer cases are shifted to earlier stages.

The small difference in total ordinary cancer diagnoses between the two strategies arises from retaining rounded stage-shift probabilities without normalization.

These findings illustrate the modeled potential of MCED screening to reduce advanced-stage cancer diagnoses.

The resulting changes in cancer stage are subsequently used to estimate treatment costs and survival outcomes.

#### Overdiagnosis

The simulation estimates 274.58 overdiagnosed cancer cases, representing approximately 0.27% of the initial cohort.

These cancers would otherwise remain undiagnosed before death. Under the model assumptions, their detection generates no additional survival benefit but may introduce treatment costs and reductions in quality of life.

Overdiagnosed cases are analyzed separately from the ordinary cancer diagnoses presented in Figures 6 and 7.

#### Population Dynamics

![Undiagnosed population by strategy](figures/mced_population.png)

*Figure 8. Changes in the alive and undiagnosed population under the two screening strategies.*

Both strategies exhibit a gradual decline in the undiagnosed population with increasing age.

During the screening period, the MCED group generally has a slightly smaller undiagnosed population because some individuals receive cancer diagnoses earlier and therefore leave the undiagnosed cohort sooner.

However, the overall population trajectories remain similar because both strategies are based on the same underlying cohort and cancer incidence data.

Although a substantial number of cancers are shifted to earlier stages, these changes occur across different ages. Some stage-shifted cases also remain within the same annual diagnosis cycle.

Consequently, the overall differences in the undiagnosed population are relatively small compared with the initial cohort size of 100,000.

The population conservation check produces the following results:

| Metric | Expected Population |
|---|---:|
| Initial population | 100,000.00 |
| Total accounted population | 100,000.00 |

This confirms that the modeled population accounting equations are internally balanced, although it does not independently establish the validity of all model assumptions.

The differences in the undiagnosed population affect the number of individuals available for subsequent screening and are incorporated into the economic evaluation.

#### MCED True-positive Detections

The interception model was integrated with the existing MCED simulation to estimate cancer detections that cannot be identified solely from stage-shift outcomes.

| Outcome | Expected Cases |
|---|---:|
| Ordinary cancer diagnoses under MCED + UC | 37,481.25 |
| Stage-shifted cases | 6,858.41 |
| Overdiagnosed cases | 274.58 |
| Estimated MCED true positives | 9,933.45 |

The estimated number of MCED true-positive detections exceeds the number of stage-shifted cases because MCED screening may detect cancer without changing its diagnosis stage or annual diagnosis cycle.

The interception model therefore provides additional information about screening performance beyond changes in cancer stage distribution.

These estimated detection counts are used in the subsequent economic evaluation to calculate incorrect cancer signal origin events and their associated diagnostic workup costs.

The integration of the interception model does not alter the previously simulated cancer stage distribution or population trajectories.

#### Interpretation of Screening Effects

Despite substantial changes in cancer stage distribution, annual diagnosis counts and undiagnosed population trajectories remain relatively similar between the two strategies.

This occurs because MCED screening primarily redistributes existing cancer diagnoses across earlier ages and stages rather than preventing cancer development.

The most substantial modeled effect of MCED screening is therefore reflected in the reduction of late-stage cancer diagnoses rather than changes in underlying cancer incidence.

The reduction in late-stage diagnoses may lead to lower treatment costs and improved survival. However, these potential benefits must be evaluated alongside additional screening costs, diagnostic workup costs, and the consequences of overdiagnosis.

The MCED simulation provides the foundation for the subsequent economic evaluation and health outcome analyses.

### 3.10 Implementation Limitations

Several approximations are introduced because the complete implementation details of the reference model are unavailable.

| Model Component | Implementation Limitation |
|---|---|
| Stage-shift probabilities | Original rounded probabilities are retained without normalization, resulting in small differences in total ordinary cancer diagnoses. |
| Interception model | The published stage-shift matrices are retained rather than being regenerated using the interception algorithm. |
| Dwell-time distribution | Cancer dwell times are approximated using independent exponential random variables. |
| Time-shift estimation | Empirical time-shift distributions depend on a finite number of random samples. |
| Annual cycle discretization | Continuous time shifts are converted into integer years, so diagnosis advancement of less than one year is not explicitly represented. |
| Same-stage detection timing | Same-stage detections are assigned zero time shift, which may underestimate their lead times. |
| Screening age boundaries | Cases shifted outside the screening period are handled using simplified diagnosis-age and stage-adjustment rules. |
| Overdiagnosis | Cancers detected within the same annual cycle as background death are not classified as overdiagnosed. |
| Population tracking | MCED population estimates are constructed by redistributing usual care diagnosis and death events rather than independently modeling disease progression. |
| Screening eligibility | Fixed eligibility fractions approximate screening eligibility without explicitly modeling individual demographic and clinical characteristics. |
| Screening adherence | The supplementary interception calculation uses population-level adherence weighting rather than independently simulated annual participation. |
| True-positive estimation | Same-stage detections are estimated using a hybrid approach because the original stage-shift matrices do not preserve complete detection pathways. |

These limitations should be considered when interpreting the simulation results.

The current model provides a transparent Python-based approximation of the MCED screening framework described by Kansal et al. (2024), supported by the interception methodology of Hubbell et al. (2021).

It is designed to evaluate changes in cancer diagnosis timing, stage distribution, and screening-related events while providing a computational foundation for subsequent cost-effectiveness analysis.


## 4. Economic Evaluation

### 4.1 Model Overview

The economic evaluation estimates the healthcare costs associated with usual care (UC) and MCED screening combined with usual care (MCED + UC).

The model adopts a US commercial healthcare payer perspective, with costs expressed in 2023 US dollars.

Three major cost components are considered:

- **Screening costs:** Costs of conventional cancer screening and additional MCED testing.
- **Diagnostic workup costs:** Additional costs associated with false-positive screening results and incorrect cancer signal origin predictions.
- **Cancer treatment costs:** Costs associated with cancer management following diagnosis.

Economic outcomes are calculated using the annual population estimates, cancer diagnosis records, and estimated MCED detection events generated by the models described in Chapters 2 and 3.

### 4.2 Input Data

The economic evaluation uses the following datasets:

| Dataset | Description | Source |
|---|---|---|
| `usual_care_screening.csv` | Conventional screening costs, compliance-adjusted screening frequencies, specificities, and eligibility fractions | Kansal et al. (2024), Supplementary Table 3, with additional eligibility assumptions |
| `workup_cost.csv` | Additional diagnostic workup costs by cancer type | Kansal et al. (2024), Supplementary Table 5 |
| `treatment_cost.csv` | Annual cancer treatment costs by cancer type and stage | Kansal et al. (2024), Supplementary Table 6 |
| `survival.csv` | Mean post-diagnosis survival by cancer type, age group, and stage | Kansal et al. (2024), Supplementary Table 8 |

The MCED true-positive estimates obtained using `sensitivity.csv` and the interception model described in Sections 3.7 and 3.8 are also used to calculate diagnostic workup costs.

#### Economic Parameters

| Parameter | Value |
|---|---:|
| Initial cohort size | 100,000 |
| MCED screening cost | $949 per test |
| MCED screening adherence | 90% |
| MCED specificity | 99.5% |
| CSO prediction accuracy | 88.7% |
| Maximum usual care screening age | 85 |
| Maximum MCED screening age | 79 |
| Annual cost discount rate | 3% |
| Cancer treatment cost duration | 5 years |
| Hematologic CSO fraction among MCED false positives | 4/33 |
| Maximum simulation age | 100 |

The hematologic CSO fraction is informed by the refined MCED test evaluated in the PATHFINDER study (Schrag et al., 2023).

The treatment and additional workup cost inputs are taken directly from the reference study without applying an additional commercial payer multiplier.

### 4.3 Discounting

Future healthcare costs are discounted to their present value at the beginning of the simulation.

For a cost $C_a$ incurred at age $a$, its discounted value is calculated as:

$$PV(C_a)=\frac{C_a}{(1+r)^{a-a_0}}$$

where:

- $r$ is the annual cost discount rate.
- $a_0$ is the initial cohort age of 50.
- $a-a_0$ represents the number of years since the simulation began.

The base-case analysis uses an annual discount rate of 3%.

Discounting is implemented through the `discount()` function in `cost.py`, which is reused across all economic cost components.

Event counts, including cancer diagnoses, false-positive results, and incorrect CSO events, are not discounted.

### 4.4 Screening Costs

#### Usual Care Screening

Conventional cancer screening includes lung, colorectal, breast, prostate, and cervical cancer screening.

The expected annual number of screening procedures for cancer type $c$ is calculated as:

$$S_{a,c}^{UC}=N_a e_c f_c$$

where:

- $N_a$ is the alive and undiagnosed population at the beginning of age $a$.
- $e_c$ is the eligible population fraction.
- $f_c$ is the compliance-adjusted annual screening frequency.

The corresponding annual screening cost is:

$$C_a^{UC}=\sum_c N_a e_c f_c C_c$$

where $C_c$ is the cost per screening procedure.

The conventional screening parameters and eligibility assumptions are described in Section 3.2.

Usual care screening costs are accumulated from age 50 through age 85.

#### MCED Screening

Annual MCED screening is introduced between ages 50 and 79.

The expected annual number of MCED tests is:

$$S_a^{MCED}=N_a A$$

where $A=0.90$ is the screening adherence rate.

The corresponding annual MCED screening cost is:

$$C_a^{MCED}=N_a A C_{test}$$

where $C_{test}=\$949$ is the cost per MCED test.

Both screening strategies incur conventional screening costs, while only the MCED + UC strategy incurs additional MCED screening costs.

Earlier cancer diagnosis may reduce subsequent screening costs because individuals leave the undiagnosed screening cohort earlier.

The total discounted screening cost is:

$$C^{screening}=\sum_a\frac{C_a^{UC}+C_a^{MCED}}{(1+r)^{a-a_0}}$$

For the usual care strategy, $C_a^{MCED}=0$.

### 4.5 Diagnostic Workup Costs

Diagnostic workup costs represent additional healthcare expenditures resulting from false-positive screening tests and incorrect cancer signal origin predictions.

The implementation separates these calculations into three components:

- Conventional screening false positives.
- MCED screening false positives.
- Incorrect cancer signal origin predictions.

#### Cancer-free Population Estimation

A false-positive result occurs when a screening test indicates the presence of cancer in an individual who does not have cancer.

Because the current model does not explicitly track the prevalence of preclinical cancers, the cancer-free screening population is approximated as:

$$H_a=\max(0,N_a-D_a-O_a)$$

where:

- $N_a$ is the beginning-of-cycle undiagnosed population.
- $D_a$ represents ordinary cancer diagnoses in the current cycle.
- $O_a$ represents overdiagnosed cancer cases in the current cycle.

For usual care, $O_a=0$.

This approximation does not fully account for individuals with preclinical cancers that remain undetected during the current cycle.

#### Usual Care False Positives

The annual number of conventional screening false-positive events is estimated as:

$$FP_{a,c}^{UC}=H_a e_c f_c(1-Sp_c)$$

where $Sp_c$ represents the specificity of the conventional screening test for cancer type $c$.

The corresponding annual diagnostic workup cost is:

$$C_a^{UC,FP}=\sum_c FP_{a,c}^{UC}W_c$$

where $W_c$ is the additional diagnostic workup cost associated with cancer type $c$.

This calculation is implemented in `calculate_uc_fp()`.

#### MCED False Positives

The annual number of MCED false-positive events is calculated as:

$$FP_a^{MCED}=H_a A(1-Sp_{MCED})$$

where:

- $A=0.90$ is the MCED screening adherence rate.
- $Sp_{MCED}=0.995$ is the MCED test specificity.

Unlike conventional screening tests, MCED can predict multiple possible cancer signal origins. Therefore, the cost associated with a false-positive result depends on the predicted cancer type and subsequent diagnostic investigations.

The current implementation uses a weighted mean workup cost informed by the PATHFINDER study.

Among 33 false-positive results obtained using the refined MCED test, four were reported with a hematologic CSO prediction.

The corresponding mean workup cost is approximated as:

$$\overline W_{FP}=\frac{4}{33}W_{\mathrm{lymphoma}}+\frac{29}{33}\overline W_{\mathrm{nonhematologic}}$$

Lymphoma workup cost is used as a proxy for hematologic investigations. The nonhematologic component is estimated using the arithmetic mean of explicitly modeled nonhematologic cancer workup costs, excluding the aggregated other-cancer category.

The annual MCED false-positive workup cost is:

$$C_a^{MCED,FP}=FP_a^{MCED}\overline W_{FP}$$

This calculation is implemented in `calculate_mced_fp()`.

False-positive events are accumulated across all screening cycles. An individual may experience more than one false-positive result during the simulation.

#### MCED True-positive Estimation

MCED true-positive counts are obtained from the interception and detection estimation procedures described in Sections 3.7 and 3.8.

The age-specific and cancer-specific detection counts are subsequently used to estimate incorrect cancer signal origin events and their associated diagnostic workup costs.

The interception algorithm is not repeated within the economic evaluation module.

#### Incorrect Cancer Signal Origin

Cancer signal origin (CSO) refers to the predicted anatomical or cancer-specific origin of a positive MCED signal.

An incorrect CSO occurs when cancer is detected but its origin is incorrectly predicted.

Incorrect CSO events are a subset of true-positive detections rather than false-positive events.

The expected number of incorrect CSO events is calculated as:

$$ICSO_{a,c}=TP_{a,c}(1-A_{CSO})$$

where $TP_{a,c}$ is the estimated number of MCED true positives and $A_{CSO}=0.887$ is the CSO prediction accuracy.

The current implementation approximates the diagnostic workup cost of an incorrect CSO using the mean workup cost of alternative explicitly modeled cancer types.

$$\overline W_{-c}=\frac{\sum_{j\in\mathcal{A}_c}W_j}{|\mathcal{A}_c|}$$

where $\mathcal{A}_c$ contains the modeled cancer categories other than the actual cancer type and the aggregated other-cancer category.

The corresponding annual incorrect CSO workup cost is:

$$C_a^{ICSO}=\sum_c ICSO_{a,c}\overline W_{-c}$$

This calculation is implemented in `calculate_incorrect_cso()`.

The use of alternative cancer workup costs with equal weights is an implementation approximation. The full CSO confusion matrix is not incorporated into the current cost model.

#### Total Diagnostic Workup Costs

The total annual diagnostic workup cost is:

$$C_a^{workup}=C_a^{UC,FP}+C_a^{MCED,FP}+C_a^{ICSO}$$

The total discounted workup cost is:

$$C^{workup}=\sum_a\frac{C_a^{workup}}{(1+r)^{a-a_0}}$$

The workup cost inputs are treated as one-time additional costs covering the diagnostic investigations associated with each event. No additional multiplication by two is applied.

The `calculate_workup_cost()` function integrates the three diagnostic event calculations, accumulates discounted costs, and stores annual event counts.

These annual event counts are reused in Chapter 5 to calculate screening-related QALY losses.

### 4.6 Post-diagnosis Survival

Post-diagnosis survival determines the duration over which cancer treatment costs and subsequent health outcomes are accumulated.

The survival module is implemented separately in `survival.py` and is shared by the economic and health outcome models.

The model uses cancer-specific, stage-specific, and age-specific mean survival estimates from Supplementary Table 8 of Kansal et al. (2024).

For ordinary cancer diagnoses, mean survival is selected according to:

- Cancer type.
- Stage at diagnosis.
- Age at original clinical diagnosis.

For MCED-detected cancers, the revised cancer stage is used together with the original clinical diagnosis age.

#### Survival Function Approximation

The reference study uses observed SEER survival data and parametric extrapolation to estimate long-term survival.

However, the complete survival curves are unavailable in the current implementation.

An exponential survival function is therefore used as an approximation:

$$S(t)=e^{-t/\mu}$$

where $\mu$ is the mean post-diagnosis survival time and $t$ represents the number of years since diagnosis.

The published mean survival estimates are provisionally treated as undiscounted survival inputs. Their precise discounting convention remains uncertain.

#### Lead Time Adjustment

Lead time is defined as the difference between the original clinical diagnosis age and the revised MCED diagnosis age:

$$L=a^{UC}-a^{MCED}$$

Following the reference model, no deaths are assumed to occur during the lead-time period.

The survival function for an ordinary MCED diagnosis is therefore approximated as:

```math
S(t)=
\begin{cases}
1, & 0\leq t\leq L \\
e^{-(t-L)/\mu}, & t\gt L
\end{cases}
```

This approach separates survival during the lead-time period from survival following the original clinical diagnosis age.

Lead time itself does not represent additional survival benefit. Earlier diagnosis reduces the amount of time spent in the undiagnosed state, while modeled survival gains arise from differences in stage-specific survival.

#### Survival of Overdiagnosed Cases

Overdiagnosed individuals are assumed to retain their original background death times.

In the current annual-cycle implementation, background deaths are assumed to occur at the midpoint of each cycle.

The remaining survival time after an overdiagnosed cancer is detected is therefore calculated as:

$$T_{OD}=a_{\mathrm{death}}+0.5-a^{MCED}$$

where $a_{\mathrm{death}}$ is the original annual background death age.

The survival function is defined as:

```math
S_{OD}(t)=
\begin{cases}
1, & 0\leq t\lt T_{OD} \\
0, & t\geq T_{OD}
\end{cases}
```

The half-year adjustment ensures consistency with the background mortality convention used in the life-year calculation.

Consequently, overdiagnosis does not generate additional survival benefits under the model assumptions.

#### Standardized Diagnosis Records

The `build_diagnosis_records()` function converts the usual care, MCED, and overdiagnosis results into a common record structure.

Each record contains:

| Field | Description |
|---|---|
| `cancer` | Cancer type |
| `stage` | Actual diagnosis stage |
| `age` | Actual diagnosis age |
| `clinical_age` | Original clinical diagnosis age, if applicable |
| `cases` | Expected number of cases |
| `lead_time` | Number of years by which diagnosis is advanced |
| `mean_survival` | Mean post-clinical-diagnosis survival, or remaining survival for overdiagnosed cases |
| `overdiagnosed` | Indicator of overdiagnosis |

These standardized records are reused for treatment costs, life years, and quality-adjusted life years, ensuring consistency across model components.

### 4.7 Cancer Treatment Costs

Cancer treatment costs depend on cancer type, stage at diagnosis, and years since diagnosis.

The model accumulates cancer-related treatment costs during the first five years after diagnosis. No additional cancer-specific treatment costs are assigned after this period.

For example, the treatment cost inputs for lung cancer are:

| Treatment Year | Stage I ($) | Stage II ($) | Stage III ($) | Stage IV ($) |
|---|---:|---:|---:|---:|
| Year 1 | 150,994 | 235,364 | 306,420 | 410,420 |
| Year 2 | 54,637 | 91,770 | 147,991 | 225,592 |
| Year 3 | 44,350 | 79,595 | 114,900 | 189,263 |
| Year 4 | 39,044 | 58,735 | 94,159 | 158,844 |
| Year 5 | 33,256 | 56,677 | 76,277 | 127,802 |
| Year 6 onward | 0 | 0 | 0 | 0 |

For a diagnosis record containing $D$ expected cancer cases diagnosed at age $a$, the discounted treatment cost is calculated as:

$$C^{treatment}=D\sum_{t=0}^{T-1}\frac{S(t)C_{c,s,t+1}}{(1+r)^{a-a_0+t}}$$

where:

- $S(t)$ is the estimated probability of surviving to the beginning of treatment year $t+1$.
- $C_{c,s,t+1}$ is the annual treatment cost for cancer type $c$ and stage $s$.
- $r$ is the annual cost discount rate.
- $T$ is the maximum number of treatment cycles permitted within the simulation horizon.

The number of treatment cycles is restricted to:

$$
T=\min(5,a_{\max}-a)
$$

where $a_{\max}=100$.

Treatment costs are therefore accumulated for up to five years after diagnosis or until the simulation reaches age 100, whichever occurs first.

This restriction ensures that treatment costs and health outcomes are evaluated over a consistent time horizon.

The use of beginning-of-year survival probabilities accounts for expected mortality before each treatment cycle but does not prorate annual costs for deaths occurring within that cycle.

Overdiagnosed cases also incur treatment costs while alive, subject to the five-year treatment cost limit and the maximum simulation age.

The `calculate_treatment_cost()` function stores:

- Total discounted treatment costs.
- Treatment costs by cancer stage.
- Treatment costs by cancer type.
- Treatment costs attributable to overdiagnosis.

Overdiagnosis-related treatment costs are already included in total treatment costs and are not added separately when calculating total healthcare costs.

### 4.8 Total Healthcare Costs

The total modeled healthcare cost is obtained by combining all three cost components:

$$C^{total}=C^{screening}+C^{workup}+C^{treatment}$$

The incremental cost of adding MCED screening is:

$$\Delta C=C^{total}_{MCED+UC}-C^{total}_{UC}$$

All cost components are accumulated at the cohort level and divided by the initial cohort size to obtain the expected discounted cost per person:

$$
\overline C=\frac{C^{total}}{N_0}
$$

where $N_0=100000$.

The resulting incremental cost is subsequently combined with incremental QALYs in Chapter 6 to calculate the incremental cost-effectiveness ratio.

### 4.9 Simulation Results and Discussion

The economic model was evaluated using the simulated cohort of 100,000 individuals initially aged 50 years.

All reported costs are discounted at an annual rate of 3% and expressed per initial cohort member unless otherwise specified.

#### Diagnostic Events

![Diagnostic events by strategy](figures/diagnostic_events.png)

*Figure 9. Expected cumulative conventional screening and MCED diagnostic events under the two screening strategies. The two panels use different vertical axis scales.*

| Outcome | Usual Care | MCED + UC |
|---|---:|---:|
| MCED true positives | 0.00 | 9,933.45 |
| UC false positives | 256,890.87 | 255,241.80 |
| MCED false positives | 0.00 | 9,999.34 |
| Incorrect CSO | 0.00 | 1,122.48 |

The model estimates approximately 9,933 MCED true-positive detections and 9,999 MCED false-positive events.

Among the estimated MCED true-positive detections, approximately 1,122 events involve an incorrect prediction of cancer signal origin.

The addition of MCED screening slightly reduces conventional screening false-positive events because earlier cancer diagnosis reduces the population available for subsequent screening.

The cumulative number of conventional screening false-positive events exceeds the initial cohort size because individuals may undergo multiple screening procedures over the simulation horizon.

Incorrect CSO events are included within MCED true-positive detections and should not be interpreted as an independent category of cancer cases.

#### Screening and Diagnostic Workup Costs

![Screening and workup costs](figures/screening_workup_costs.png)

*Figure 10. Discounted screening and additional diagnostic workup costs per person.*

| Cost Component | Usual Care ($) | MCED + UC ($) |
|---|---:|---:|
| UC screening | 8,015.05 | 7,968.88 |
| MCED screening | 0.00 | 13,707.26 |
| **Total screening** | **8,015.05** | **21,676.14** |
| UC false-positive workup | 8,487.53 | 8,435.80 |
| MCED false-positive workup | 0.00 | 371.29 |
| Incorrect CSO workup | 0.00 | 36.78 |
| **Total workup** | **8,487.53** | **8,843.87** |

Adding MCED screening increases discounted screening costs by approximately $13,661 per person.

Conventional screening costs decrease slightly because some individuals receive cancer diagnoses earlier and leave the screening population.

Additional diagnostic workup costs increase by approximately $356 per person.

Most of this increase results from MCED false-positive investigations, while incorrect CSO events contribute a relatively small additional cost.

The direct cost of MCED testing represents the largest additional screening-related expenditure.

#### Cancer Treatment Costs

![Cancer treatment costs by stage](figures/treatment_costs_by_stage.png)

*Figure 11. Discounted cancer treatment costs per initial cohort member, stratified by stage at diagnosis.*

| Cancer Stage | Usual Care ($) | MCED + UC ($) | Incremental Cost ($) |
|---|---:|---:|---:|
| Stage I | 13,728.71 | 19,591.28 | +5,862.57 |
| Stage II | 13,619.40 | 19,159.35 | +5,539.95 |
| Stage III | 14,104.71 | 10,990.54 | −3,114.17 |
| Stage IV | 27,213.39 | 12,109.98 | −15,103.41 |
| **Total** | **68,666.21** | **61,851.15** | **−6,815.06** |

The introduction of MCED screening changes the distribution of cancer treatment expenditures across stages.

Treatment expenditures for Stage I and Stage II cancers increase because more cancers are diagnosed at earlier stages.

Longer expected post-diagnosis survival may also increase the duration of treatment cost accumulation. Furthermore, earlier treatment expenditures are subject to less discounting.

In contrast, treatment expenditures for Stage III and Stage IV cancers decrease substantially.

Stage IV treatment expenditures decline by approximately $15,103 per initial cohort member, representing a reduction of approximately 55.5% and the largest stage-specific cost reduction.

The reduction in advanced-stage treatment expenditures exceeds the increase in early-stage treatment expenditures.

Overall, the model estimates a reduction in discounted cancer treatment costs of $6,815.06 per person, or approximately 9.9% relative to usual care.

These results illustrate the economic mechanism through which earlier cancer detection may reduce downstream treatment expenditures.

#### Total Healthcare Costs

![Total healthcare costs](figures/total_healthcare_costs.png)

*Figure 12. Composition of total discounted healthcare costs per person.*

| Cost Component | Usual Care ($) | MCED + UC ($) |
|---|---:|---:|
| Screening | 8,015.05 | 21,676.14 |
| Diagnostic workup | 8,487.53 | 8,843.87 |
| Cancer treatment | 68,666.21 | 61,851.15 |
| **Total** | **85,168.79** | **92,371.16** |

Cancer treatment represents the largest component of total modeled healthcare costs under both screening strategies.

Under usual care, cancer treatment accounts for approximately 80.6% of total healthcare costs. With MCED screening, this proportion decreases to approximately 67.0%, while the relative contribution of screening expenditures increases.

Although MCED screening reduces expected cancer treatment expenditures, these savings do not fully offset the additional screening and diagnostic workup costs.

The estimated total discounted cost increases from $85,168.79 per person under usual care to $92,371.16 per person under MCED combined with usual care.

This corresponds to an increase of approximately 8.5% in total modeled healthcare costs.

#### Incremental Cost Breakdown

![Incremental cost breakdown](figures/incremental_costs.png)

*Figure 13. Differences in discounted cost components between MCED + UC and usual care. Positive values represent additional expenditures, while negative values represent cost savings.*

| Component | Incremental Cost ($) |
|---|---:|
| Screening | +13,661.08 |
| Diagnostic workup | +356.34 |
| Cancer treatment | −6,815.06 |
| **Total** | **+7,202.36** |

The combined incremental screening and diagnostic workup costs amount to $14,017.42 per person.

The reduction in cancer treatment expenditures offsets approximately 48.6% of these additional costs.

The remaining incremental cost is $7,202.36 per person.

Small differences between displayed totals and the sums or differences of rounded component values arise from numerical rounding. Incremental outcomes are calculated using the full-precision simulation results.

These findings demonstrate the economic trade-off associated with MCED screening: additional investments in screening and diagnostic investigations may reduce downstream cancer treatment expenditures.

However, MCED screening is not cost-saving under the current model assumptions.

Incremental cost alone is insufficient to determine whether MCED screening is cost-effective. The health benefits estimated in Chapter 5 must also be considered.

### 4.10 Implementation Limitations

Several approximations are introduced because the complete implementation details and underlying patient-level data of the reference model are unavailable.

| Model Component | Implementation Limitation |
|---|---|
| Screening eligibility | Fixed population eligibility fractions approximate screening eligibility without explicitly modeling individual demographic and clinical risk factors. |
| Cancer-free population | Annual diagnoses are subtracted from the undiagnosed population, which does not fully account for preclinical cancer prevalence. |
| MCED true positives | Detection counts are estimated using a hybrid of published stage-shift matrices and an interception algorithm. |
| Screening adherence | The interception calculation approximates adherence using population-level weighting rather than explicitly modeling independent annual participation. |
| MCED false-positive workup | Hematologic and nonhematologic workup costs are approximated using a limited clinical sample and group-level mean costs. |
| Incorrect CSO workup | Alternative cancer workup costs are averaged without incorporating the full CSO confusion matrix. |
| Survival distribution | Exponential survival functions approximate the unavailable complete SEER-based survival curves. |
| Mean survival inputs | Published mean survival estimates are provisionally interpreted as undiscounted survival inputs; their precise discounting convention remains uncertain. |
| Long-term survival | The age-specific background survival constraint used in the reference model has not been fully reconstructed. |
| Simulation horizon | Treatment costs and health outcomes are truncated at age 100 rather than evaluated over an unrestricted lifetime horizon. |
| Cycle timing | Cancer diagnoses occur at the beginning of annual cycles, while background deaths are assumed to occur at cycle midpoints. |
| Treatment cost accumulation | Annual costs are weighted by beginning-of-year survival probabilities without explicitly prorating costs for deaths occurring within each cycle. |
| Cost discounting | Costs are discounted at annual cycle boundaries without half-cycle correction. |

These assumptions should be considered when interpreting the estimated economic outcomes.

The current implementation provides a transparent Python-based approximation of the original economic model rather than an exact reconstruction.

Nevertheless, it establishes a consistent computational framework for estimating screening costs, diagnostic workup costs, treatment expenditures, and incremental healthcare costs under different MCED screening scenarios.



## 5. Health Outcomes

### 5.1 Model Overview

The health outcome model evaluates the expected survival and quality of life associated with usual care (UC) and MCED screening combined with usual care (MCED + UC).

Two primary health outcomes are considered:

- **Life years (LY):** Expected survival time accumulated by the simulated population.
- **Quality-adjusted life years (QALYs):** Expected survival time adjusted for health-related quality of life.

Health outcomes are calculated using the population trajectories, cancer diagnosis records, survival estimates, and diagnostic events generated in previous chapters.

### 5.2 Input Data

In addition to the datasets described in previous chapters, the health outcome model uses two utility datasets.

| Dataset | Description | Source |
|---|---|---|
| `baseline_utility.csv` | Age-specific general population utility | Janssen and Szende (2014) |
| `cancer_utility.csv` | Cancer-specific and stage-specific utility multipliers | Tafazzoli et al. (2022), Supplementary Table 5 |
| `survival.csv` | Cancer-specific, age-specific, and stage-specific mean survival | Kansal et al. (2024), Supplementary Table 8 |

The cancer utility multipliers are obtained from the earlier economic model described by Tafazzoli et al. (2022), because the complete utility parameter table used in the 2024 reference model is unavailable.

#### Baseline Utility

The baseline utility represents the expected health-related quality of life of individuals in the general population.

| Age Group | Baseline Utility |
|---|---:|
| 50–54 | 0.855 |
| 55–64 | 0.830 |
| 65–74 | 0.817 |
| 75–99 | 0.755 |

The utility value for individuals aged 75 years or older is applied throughout the remaining simulation horizon.

#### Health Outcome Parameters

| Parameter | Value |
|---|---:|
| Annual health discount rate | 3% |
| Cancer-related utility adjustment duration | 5 years |
| False-positive disutility | 0.05 |
| Incorrect CSO disutility | 0.05 |
| Screening-related disutility duration | 0.5 years |
| Maximum simulation age | 100 |

### 5.3 Life Years

Total life years are calculated by combining survival before and after cancer diagnosis:

$$
LY^{total}=LY^{pre}+LY^{post}
$$

#### Pre-diagnosis Life Years

The alive and undiagnosed population contributes life years before receiving a cancer diagnosis.

Cancer diagnoses are assumed to occur at the beginning of each annual cycle, while background deaths are assumed to occur at the midpoint of the cycle.

The expected pre-diagnosis person-years at age $a$ are calculated as:

$$
Y_a^{pre}=N_a-D_a-O_a-\frac{M_a}{2}
$$

where $N_a$ is the beginning-of-cycle undiagnosed population, $D_a$ represents ordinary cancer diagnoses, $O_a$ represents overdiagnosed cancer cases, and $M_a$ represents background deaths.

The total discounted pre-diagnosis life years are:

$$LY^{pre}=\sum_a\frac{Y_a^{pre}}{(1+r)^{a-a_0}}$$

where $r=0.03$ and $a_0=50$.

#### Post-diagnosis Life Years

Post-diagnosis life years are estimated using the survival functions introduced in Section 4.6.

For ordinary cancer diagnoses, the expected survival time within an annual cycle is approximated using the trapezoidal rule:

$$Y_t^{post}=D\frac{S(t)+S(t+1)}{2}$$

where $D$ is the expected number of diagnosed cases and $S(t)$ is the probability of surviving to time $t$ after diagnosis.

The discounted post-diagnosis life years are accumulated across all diagnosis records and subsequent annual cycles, up to age 100.

For MCED-detected cancers, survival during the lead-time period is explicitly included before applying the stage-specific post-clinical-diagnosis survival function.

Lead time itself does not constitute additional survival benefit because the corresponding pre-diagnosis survival time is reduced.

For overdiagnosed cancers, the original background death age is preserved, with a half-year adjustment to maintain consistency with the background mortality convention.

### 5.4 Quality-adjusted Life Years

QALYs incorporate both survival duration and health-related quality of life.

For a period of survival with utility $u$, the corresponding QALY contribution is:

$$
QALY=LY\times u
$$

Because utility changes with age, cancer diagnosis status, and time since diagnosis, QALYs are accumulated across annual simulation cycles.

#### Pre-diagnosis QALYs

Before cancer diagnosis, individuals are assigned their age-specific baseline utility.

$$QALY^{pre}=\sum_a\frac{Y_a^{pre}u_a}{(1+r)^{a-a_0}}$$

where $u_a$ is the general population utility at age $a$.

#### Post-diagnosis QALYs

After cancer diagnosis, baseline utility is adjusted using a cancer-specific and stage-specific multiplier.

For cancer type $c$ and stage $s$, the utility at time $t$ after diagnosis is:

$$
u_{c,s}(a,t)=
\begin{cases}
u_{a+t}m_{c,s}, & 0\leq t<5\\
u_{a+t}, & t\geq5
\end{cases}
$$

where $m_{c,s}$ is the corresponding cancer utility multiplier.

Cancer-related utility adjustments are applied during the first five years after diagnosis. Subsequently, surviving individuals return to their age-specific baseline utility.

The discounted post-diagnosis QALYs for a diagnosis record are calculated as:

$$QALY^{post}=\sum_t\frac{Y_t^{post}u_{c,s}(a,t)}{(1+r)^{a-a_0+t}}$$

Overdiagnosed individuals also receive cancer-related utility adjustments because their diagnoses and subsequent management may reduce quality of life without extending survival.

### 5.5 Screening-related Disutility

False-positive screening results and incorrect cancer signal origin predictions may negatively affect quality of life through anxiety and additional diagnostic investigations.

Each event is assigned a utility decrement of 0.05 lasting six months.

The undiscounted QALY loss per event is:

$$
L_{event}=0.05\times0.5=0.025
$$

The total discounted screening-related QALY loss is:

$$QALY^{loss}=\sum_a\frac{(FP_a^{UC}+FP_a^{MCED}+ICSO_a)L_{event}}{(1+r)^{a-a_0}}$$

The annual event counts are obtained directly from the diagnostic workup model described in Chapter 4.

The total net QALYs are calculated as:

$$QALY^{total}=QALY^{pre}+QALY^{post}-QALY^{loss}$$

All health outcomes are divided by the initial cohort size to obtain discounted outcomes per person.

### 5.6 Simulation Results and Discussion

#### Life Years

![Life years by strategy](figures/life_years.png)

*Figure 14. Discounted pre-diagnosis and post-diagnosis life years per person.*

| Outcome | Usual Care | MCED + UC |
|---|---:|---:|
| Pre-diagnosis LY | 16.94 | 16.84 |
| Post-diagnosis LY | 1.90 | 2.14 |
| **Total LY** | **18.84** | **18.99** |

The addition of MCED screening reduces the time spent in the undiagnosed state because some cancers are diagnosed earlier.

However, the increase in post-diagnosis life years exceeds the reduction in pre-diagnosis life years, resulting in a net survival benefit.

The estimated incremental discounted survival benefit is 0.1453 life years per initial cohort member.

The survival benefit is driven by the modeled improvement in cancer stage at diagnosis and the associated stage-specific survival estimates.

#### Quality-adjusted Life Years

![Quality-adjusted life years by strategy](figures/qalys.png)

*Figure 15. Discounted pre-diagnosis, post-diagnosis, and total net QALYs per person.*

| Outcome | Usual Care | MCED + UC |
|---|---:|---:|
| Pre-diagnosis QALY | 13.97 | 13.89 |
| Post-diagnosis QALY | 1.34 | 1.53 |
| Screening-related QALY loss | 0.04 | 0.05 |
| **Total QALY** | **15.26** | **15.37** |

The MCED strategy generates additional post-diagnosis QALYs despite a reduction in pre-diagnosis QALYs and an increase in screening-related disutility.

The estimated net incremental health benefit is 0.1113 discounted QALYs per person.

Small inconsistencies between displayed component sums and totals arise from rounding.

#### Incremental Health Outcomes

![Incremental health outcomes](figures/incremental_health.png)

*Figure 16. Incremental discounted life years and QALYs associated with MCED screening.*

| Outcome | Incremental Benefit per Person |
|---|---:|
| Life years | +0.1453 |
| QALYs | +0.1113 |

The QALY gain is smaller than the life-year gain because additional survival time is adjusted for age-related utility, cancer-related reductions in quality of life, and screening-related disutility.

Overall, the model predicts positive net survival and quality-adjusted survival benefits associated with MCED screening under the specified assumptions.

### 5.7 Implementation Limitations

The health outcome model includes several implementation approximations:

| Component | Limitation |
|---|---|
| Survival function | Exponential survival functions approximate the unavailable complete survival curves. |
| Mean survival | The published mean survival estimates are provisionally treated as undiscounted inputs. |
| Simulation horizon | Survival and QALY calculations are truncated at age 100. |
| Baseline utility | A constant utility value is assigned to individuals aged 75 years and older. |
| Cancer utility | Utility multipliers are obtained from the earlier 2022 economic model. |
| Cycle timing | Cancer diagnoses occur at the beginning of annual cycles, while background deaths are assigned to cycle midpoints. |
| Survival integration | Post-diagnosis survival is approximated using annual trapezoidal integration. |
| Screening disutility | Event-specific QALY losses are additive, without explicitly modeling overlapping periods of disutility. |

The estimated health benefits should therefore be interpreted as model-based predictions rather than directly observed clinical survival benefits.


## 6. Cost-effectiveness Analysis

### 6.1 Model Overview

The cost-effectiveness analysis combines the economic outcomes described in Chapter 4 with the health outcomes described in Chapter 5.

The objective is to evaluate whether the additional health benefits associated with MCED screening justify its additional healthcare costs.

All costs and health outcomes are expressed as discounted values per initial cohort member.

### 6.2 Incremental Cost-effectiveness Ratio

The incremental cost of introducing MCED screening is calculated as:

$$
\Delta C=C_{MCED+UC}-C_{UC}
$$

The incremental health benefit is calculated as:

$$
\Delta Q=QALY_{MCED+UC}-QALY_{UC}
$$

The incremental cost-effectiveness ratio (ICER) is defined as:

$$
ICER=\frac{\Delta C}{\Delta Q}
$$

The ICER represents the additional healthcare expenditure required to obtain one additional quality-adjusted life year.

### 6.3 Simulation Results

| Outcome | Usual Care | MCED + UC |
|---|---:|---:|
| Screening cost ($) | 8,015.05 | 21,676.14 |
| Diagnostic workup cost ($) | 8,487.53 | 8,843.87 |
| Cancer treatment cost ($) | 68,666.21 | 61,851.15 |
| Total healthcare cost ($) | 85,168.79 | 92,371.16 |
| Discounted life years | 18.84 | 18.99 |
| Discounted QALYs | 15.26 | 15.37 |

The incremental cost-effectiveness outcomes are summarized below.

| Incremental Outcome | Result |
|---|---:|
| Incremental cost | $7,202.36 |
| Incremental life years | 0.1453 |
| Incremental QALYs | 0.1113 |
| **ICER** | **$64,697.67/QALY** |

Although MCED screening reduces cancer treatment costs, the treatment cost savings do not completely offset the additional screening and diagnostic workup expenditures.

The MCED strategy therefore produces both higher total costs and greater expected health benefits.

The ICER is calculated using the full-precision simulation outputs rather than the rounded values displayed in the tables.

### 6.4 Cost-effectiveness Plane

![Cost-effectiveness plane](figures/cost_effectiveness_plane.png)

*Figure 17. Incremental costs and QALYs associated with MCED screening relative to usual care.*

The MCED strategy lies in the upper-right quadrant of the cost-effectiveness plane, indicating that it is more costly and more effective than usual care alone.

The cost-effectiveness of the intervention depends on the willingness-to-pay (WTP) threshold, which represents the maximum acceptable expenditure per additional QALY.

| WTP Threshold | Cost-effectiveness Conclusion |
|---|---|
| $50,000/QALY | Not cost-effective |
| $100,000/QALY | Cost-effective |
| $150,000/QALY | Cost-effective |

At an illustrative WTP threshold of $100,000 per QALY, the model predicts that MCED screening is cost-effective.

However, MCED screening is not cost-saving because its total healthcare costs remain higher than those of usual care.

### 6.5 Discussion

The modeled economic and health benefits of MCED screening primarily arise from changes in the distribution of cancer stages at diagnosis.

Earlier-stage detection reduces expected expenditures associated with advanced-stage cancer and increases modeled post-diagnosis survival.

These benefits are accompanied by additional screening expenditures, false-positive diagnostic investigations, incorrect cancer signal origin predictions, and the consequences of overdiagnosis.

Under the current model assumptions, the additional health benefits are sufficient to justify the additional costs at a WTP threshold of $100,000 per QALY.

Nevertheless, the estimated ICER remains dependent on the underlying assumptions regarding cancer incidence, stage-shift probabilities, screening performance, survival, treatment costs, and health-related utility.

The current results represent a deterministic base-case analysis and do not quantify parameter uncertainty or the probability that MCED screening is cost-effective.

The completed base-case model provides a computational framework for investigating how differences in baseline cancer risk may influence the cost-effectiveness of MCED screening.


## 7. Baseline Cancer Risk Analysis

### 7.1 Research Objective

After establishing the base-case MCED cost-effectiveness model, this chapter extends the computational framework to investigate the relationship between baseline cancer risk and the cost-effectiveness of MCED screening.

The primary research question is:

**How does baseline cancer risk influence the cost-effectiveness of MCED screening?**

The research hypothesis is that MCED screening becomes more cost-effective as baseline cancer risk increases.

Higher-risk populations are expected to experience more cancer diagnoses, creating additional opportunities for earlier detection, reductions in advanced-stage cancer treatment expenditures, and improvements in health outcomes.

In addition to evaluating this relationship, the analysis estimates the critical cancer risk multipliers at which MCED screening becomes cost-effective under different willingness-to-pay thresholds or becomes cost-saving.

### 7.2 Risk Scenario Design

#### Baseline Cancer Risk Multiplier

A baseline cancer risk multiplier is introduced to adjust the original age-specific, cancer-specific, and stage-specific incidence rates.

Let $R$ represent the baseline cancer risk multiplier. The adjusted incidence rate is calculated as:

$$I_{a,c,s}^{risk}=R I_{a,c,s}^{base}$$

where:

- $I_{a,c,s}^{base}$ is the original cancer incidence rate.
- $I_{a,c,s}^{risk}$ is the adjusted cancer incidence rate.
- $a$ denotes age.
- $c$ denotes cancer type.
- $s$ denotes cancer stage.
- $R$ represents the relative cancer incidence level.

A multiplier of 1.0 reproduces the original base-case incidence rates. Values below 1.0 represent lower incidence levels, while values above 1.0 represent elevated incidence levels.

#### Risk Scenarios

Eight hypothetical cancer risk scenarios are evaluated.

| Risk Multiplier | Scenario |
|---:|---|
| 0.50 | Lower risk |
| 0.75 | Moderately lower risk |
| 1.00 | Base case |
| 1.25 | Moderately elevated risk |
| 1.50 | Elevated risk |
| 2.00 | High risk |
| 2.50 | Very high risk |
| 3.00 | Very high risk |

The selected multipliers are hypothetical scenario parameters rather than empirically estimated risk ratios for specific clinical subpopulations.

To isolate the impact of baseline cancer incidence, all other model parameters are held constant.

| Model Parameter | Treatment Across Scenarios |
|---|---|
| Cancer incidence | Adjusted using the risk multiplier |
| Initial cohort size | Unchanged |
| Background mortality | Unchanged |
| Cancer stage-shift probabilities | Unchanged |
| Cancer dwell times | Unchanged |
| MCED sensitivity and specificity | Unchanged |
| Screening adherence | Unchanged |
| Screening and diagnostic costs | Unchanged |
| Cancer treatment costs | Unchanged |
| Post-diagnosis survival | Unchanged |
| Health utility parameters | Unchanged |
| Undiagnosed cancer prevalence among background deaths | Unchanged |

Although incidence rates are multiplied by a constant factor, cumulative cancer diagnoses are not expected to increase proportionally because earlier cancer diagnoses reduce the population available for subsequent diagnosis.

### 7.3 Computational Implementation

The existing base-case model is reorganized into a reusable simulation framework.

Two additional Python modules are introduced.

| Module | Function |
|---|---|
| `simulation.py` | Loads model inputs, adjusts cancer incidence, and executes the complete simulation |
| `risk_analysis.py` | Evaluates risk scenarios, estimates critical risk thresholds, and exports simulation results |

#### Input Data and Precomputation

The `load_inputs()` function loads all required datasets and precomputes the empirical time-shift distributions and same-stage detection probabilities.

Because cancer dwell times, detection sensitivities, and stage-shift probabilities remain unchanged across risk scenarios, the same precomputed distributions are reused.

This approach reduces redundant calculations and prevents differences in random sampling from introducing additional variation across risk scenarios.

#### Incidence Adjustment

The `adjust_incidence()` function generates a new incidence dictionary by multiplying each original cancer incidence rate by the specified risk multiplier.

The original incidence dictionary remains unchanged, ensuring that each risk scenario is calculated independently from the same baseline data.

#### Scenario Simulation

The `run_simulation()` function executes the complete cost-effectiveness model for a specified cancer risk multiplier.

Each simulation includes:

1. Adjustment of baseline cancer incidence.
2. Usual care population simulation.
3. MCED stage-shift and time-shift estimation.
4. Overdiagnosis and population tracking.
5. MCED true-positive estimation.
6. Screening and diagnostic workup cost estimation.
7. Post-diagnosis survival and cancer treatment cost estimation.
8. Calculation of discounted life years and QALYs.
9. Calculation of incremental costs and ICER.

The `run_risk_analysis()` function repeatedly calls the simulation function for each specified risk scenario and stores the corresponding summary outcomes. The scenario results are exported to `results/risk_analysis.csv`.

#### Base-case Consistency Check

The simulation with a risk multiplier of 1.0 is used to verify that reorganizing the original model does not alter its reported base-case outcomes.

| Outcome | Base-case Result | Risk Scenario R = 1.0 |
|---|---:|---:|
| UC ordinary cancer diagnoses | 37,538.53 | 37,538.53 |
| Stage-shifted cases | 6,858.41 | 6,858.41 |
| Overdiagnosed cases | 274.58 | 274.58 |
| MCED true positives | 9,933.45 | 9,933.45 |
| Incremental cost ($) | 7,202.36 | 7,202.36 |
| Incremental LY | 0.1453 | 0.1453 |
| Incremental QALY | 0.1113 | 0.1113 |
| ICER ($/QALY) | 64,697.67 | 64,697.67 |

The reported outcomes are identical at the displayed precision, confirming consistency between the original base-case calculation and the reorganized simulation framework.


### 7.4 Critical Risk Threshold Estimation

#### ICER-based Threshold Estimation

The eight predefined risk scenarios provide discrete estimates of MCED cost-effectiveness. To identify more precise risk thresholds, the bisection method is applied directly to the incremental cost-effectiveness ratio (ICER).

For a given risk multiplier $R$, the ICER is calculated as:

$$ICER(R)=\frac{\Delta C(R)}{\Delta Q(R)}$$

where:

- $\Delta C(R)$ is the incremental discounted healthcare cost per person.
- $\Delta Q(R)$ is the incremental discounted QALY per person.
- $R$ is the baseline cancer risk multiplier.

For a willingness-to-pay threshold $\lambda$, the objective function is defined as:

$$f(R)=ICER(R)-\lambda$$

When incremental QALYs are positive, the cost-effectiveness decision can be expressed as:

```math
\begin{cases}
f(R)>0, & \text{Not cost-effective}\\
f(R)=0, & \text{Cost-effectiveness boundary}\\
f(R)\lt 0, & \text{Cost-effective}
\end{cases}
```

The critical risk multiplier $R^*$ satisfies:

$$ICER(R^*)=\lambda$$

All evaluated risk scenarios produce positive incremental QALYs. The implementation also checks that incremental QALYs remain positive during threshold estimation.

#### Bisection Method

The initial search interval $[R_l,R_u]$ is selected from adjacent risk scenarios that bracket the target willingness-to-pay threshold:

$$f(R_l)\geq 0$$

$$f(R_u)\leq 0$$

The midpoint of the interval is calculated as:

$$R_m=\frac{R_l+R_u}{2}$$

The complete simulation is executed at $R_m$ to calculate the corresponding ICER.

- If $ICER(R_m)>\lambda$, the lower boundary is replaced by $R_m$.
- Otherwise, the upper boundary is replaced by $R_m$.

The process continues until:

$$R_u-R_l\leq\epsilon$$

where:

$$\epsilon=0.001$$

The midpoint of the final search interval is returned as the estimated critical risk multiplier.

The algorithm is implemented in `find_risk_threshold()` in `risk_analysis.py`.

This method assumes that the ICER function is continuous within the search interval and that incremental QALYs remain positive. The observed scenario results show a decreasing ICER trend, although global monotonicity is not formally established.

#### Computational Complexity

Each bisection iteration reduces the search interval by half.

After $k$ iterations, the interval width becomes:

$$\frac{R_u-R_l}{2^k}$$

The number of required iterations is:

$$k=\left\lceil\log_2\left(\frac{R_u-R_l}{\epsilon}\right)\right\rceil$$

Therefore, the iteration complexity is:

$$O\left(\log_2\frac{R_u-R_l}{\epsilon}\right)$$

Since each iteration requires a complete simulation, the overall computational complexity is:

$$O\left(T_{sim}\log_2\frac{R_u-R_l}{\epsilon}\right)$$

where $T_{sim}$ represents the computational cost of one complete simulation.

The initial search intervals have widths of 0.25 or 0.50. With a tolerance of 0.001, eight or nine iterations are required per threshold, excluding endpoint evaluations and the final simulation.

#### Cost-saving Threshold

The cost-saving boundary is estimated using the same bisection algorithm with a willingness-to-pay threshold of zero.

$$ICER(R^*)=\frac{\Delta C(R^*)}{\Delta Q(R^*)}=0$$

Since incremental QALYs are positive, this is equivalent to:

$$\Delta C(R^*)=0$$

At this threshold, MCED screening approaches cost neutrality while maintaining positive incremental health benefits.

When incremental healthcare costs become negative and incremental QALYs remain positive, MCED screening becomes a dominant strategy relative to usual care.

The threshold results are exported to `results/risk_thresholds.csv`.


### 7.5 Simulation Results and Discussion

#### Cancer Diagnoses and Stage Shifts

![Cancer diagnoses and stage shifts by baseline risk](figures/risk_cancer_diagnoses.png)

*Figure 18. Cumulative ordinary cancer diagnoses under usual care and stage-shifted cancer cases across baseline cancer risk scenarios.*

| Risk Multiplier | UC Ordinary Diagnoses | Stage-shifted Cases |
|---:|---:|---:|
| 0.50 | 21,499.09 | 3,822.34 |
| 0.75 | 30,097.59 | 5,427.75 |
| 1.00 | 37,538.53 | 6,858.41 |
| 1.25 | 43,990.18 | 8,133.24 |
| 1.50 | 49,595.37 | 9,269.12 |
| 2.00 | 58,733.30 | 11,182.66 |
| 2.50 | 65,720.71 | 12,701.09 |
| 3.00 | 71,114.62 | 13,905.60 |

The cumulative number of ordinary cancer diagnoses increases with baseline cancer risk.

At a risk multiplier of 0.5, approximately 21,499 individuals receive an ordinary cancer diagnosis under usual care. This number increases to approximately 71,115 at a risk multiplier of 3.0.

However, cumulative cancer diagnoses do not increase proportionally with the risk multiplier.

This nonlinear relationship results from the gradual depletion of the undiagnosed population. As cancer incidence increases, more individuals receive cancer diagnoses earlier and leave the population at risk of subsequent first cancer diagnosis.

The number of stage-shifted cases also increases across the evaluated scenarios, from approximately 3,822 at a risk multiplier of 0.5 to approximately 13,906 at a risk multiplier of 3.0.

These results indicate that elevated cancer incidence provides more opportunities for MCED screening to shift cancer diagnoses toward earlier stages.

The cumulative ordinary cancer diagnoses under UC and MCED + UC remain similar within each risk scenario because MCED screening primarily redistributes existing cancer diagnoses rather than preventing cancer development.

Small differences in ordinary diagnosis counts arise from the use of rounded stage-shift probabilities without normalization.

#### Late-stage Cancer Diagnoses

![Late-stage diagnoses by baseline risk](figures/risk_late_stage.png)

*Figure 19. Expected cumulative Stage III and Stage IV ordinary cancer diagnoses across baseline cancer risk scenarios.*

| Risk Multiplier | UC Late-stage Diagnoses | MCED + UC Late-stage Diagnoses | Reduction |
|---:|---:|---:|---:|
| 0.50 | 7,829.18 | 4,914.17 | 2,915.01 |
| 0.75 | 10,921.97 | 6,787.06 | 4,134.91 |
| 1.00 | 13,575.99 | 8,356.58 | 5,219.41 |
| 1.25 | 15,857.29 | 9,673.89 | 6,183.40 |
| 1.50 | 17,821.72 | 10,781.57 | 7,040.15 |
| 2.00 | 20,981.55 | 12,503.68 | 8,477.87 |
| 2.50 | 23,352.62 | 13,740.32 | 9,612.30 |
| 3.00 | 25,148.17 | 14,641.59 | 10,506.58 |

The number of late-stage cancer diagnoses increases with baseline cancer risk under both screening strategies.

Nevertheless, MCED screening consistently reduces late-stage cancer diagnoses relative to usual care within every evaluated risk scenario.

The absolute reduction in late-stage diagnoses increases from approximately 2,915 cases in the lowest-risk scenario to approximately 10,507 cases in the highest-risk scenario.

This increasing reduction in late-stage diagnoses provides a mechanism for greater treatment cost savings and improved post-diagnosis survival.

The reduction in late-stage diagnoses differs from the total number of stage-shifted cases because some stage shifts occur within the early-stage or late-stage categories.

For example, a shift from Stage II to Stage I or from Stage IV to Stage III is counted as a stage-shifted case but does not change the total number of late-stage diagnoses.

#### MCED Detection and Overdiagnosis

| Risk Multiplier | MCED True Positives | Overdiagnosed Cases |
|---:|---:|---:|
| 0.50 | 5,675.28 | 317.52 |
| 0.75 | 7,921.24 | 295.06 |
| 1.00 | 9,933.45 | 274.58 |
| 1.25 | 11,736.44 | 255.90 |
| 1.50 | 13,352.22 | 238.84 |
| 2.00 | 16,098.83 | 208.99 |
| 2.50 | 18,307.36 | 183.97 |
| 3.00 | 20,085.26 | 162.92 |

The estimated number of MCED true-positive detections increases across the evaluated risk scenarios, reflecting the greater number of cancer cases available for detection.

In contrast, the estimated number of overdiagnosed cases decreases as baseline cancer risk increases.

This pattern arises from the structure of the current model. Potential overdiagnosed cases are generated from background deaths among undiagnosed individuals using a fixed undiagnosed cancer prevalence of 5%.

As cancer incidence increases, more individuals leave the undiagnosed population through cancer diagnosis, reducing the number of background deaths among individuals remaining in this population.

Consequently, fewer potential overdiagnosed cases are generated.

This finding reflects the fixed overdiagnosis assumptions and population accounting structure of the model rather than direct clinical evidence that higher cancer risk necessarily reduces overdiagnosis.

#### Incremental Healthcare Costs

![Incremental costs by baseline risk](figures/risk_incremental_costs.png)

*Figure 20. Discounted incremental screening, diagnostic workup, cancer treatment, and total healthcare costs per person across baseline cancer risk scenarios.*

| Risk Multiplier | Screening ($) | Workup ($) | Treatment ($) | Total ($) |
|---:|---:|---:|---:|---:|
| 0.50 | 14,512.06 | 385.93 | −3,426.97 | 11,471.01 |
| 0.75 | 14,074.67 | 370.56 | −5,196.48 | 9,248.74 |
| 1.00 | 13,661.08 | 356.34 | −6,815.06 | 7,202.36 |
| 1.25 | 13,269.69 | 343.17 | −8,297.01 | 5,315.84 |
| 1.50 | 12,898.98 | 330.95 | −9,655.23 | 3,574.70 |
| 2.00 | 12,214.19 | 309.00 | −12,045.74 | 477.45 |
| 2.50 | 11,596.85 | 289.92 | −14,066.42 | −2,179.66 |
| 3.00 | 11,038.46 | 273.22 | −15,782.16 | −4,470.49 |

Incremental healthcare costs decrease as baseline cancer risk increases.

Three mechanisms contribute to this relationship.

First, cancer treatment cost savings increase substantially. At a risk multiplier of 0.5, the estimated treatment cost saving is $3,426.97 per person. At a risk multiplier of 3.0, this saving increases to $15,782.16 per person.

Second, incremental screening costs decrease as more individuals receive cancer diagnoses and leave the screening population. Consequently, fewer screening procedures are accumulated over the simulation horizon.

Third, incremental diagnostic workup costs decrease modestly across the evaluated scenarios, reflecting changes in the modeled screening population and diagnostic event counts.

The increase in cancer treatment cost savings represents the largest contribution to the reduction in incremental healthcare costs.

At a risk multiplier of 2.0, the additional total healthcare cost decreases to $477.45 per person.

At risk multipliers of 2.5 and 3.0, treatment cost savings exceed additional screening and diagnostic workup expenditures, resulting in net healthcare cost savings.

#### Incremental Health Outcomes

![Incremental QALYs by baseline risk](figures/risk_incremental_qalys.png)

*Figure 21. Discounted incremental QALYs per person across baseline cancer risk scenarios.*

| Risk Multiplier | Incremental LY | Incremental QALY |
|---:|---:|---:|
| 0.50 | 0.0784 | 0.0584 |
| 0.75 | 0.1131 | 0.0859 |
| 1.00 | 0.1453 | 0.1113 |
| 1.25 | 0.1750 | 0.1350 |
| 1.50 | 0.2026 | 0.1569 |
| 2.00 | 0.2519 | 0.1965 |
| 2.50 | 0.2947 | 0.2309 |
| 3.00 | 0.3318 | 0.2610 |

Both incremental life years and incremental QALYs increase with baseline cancer risk.

The incremental QALY benefit increases from 0.0584 per person at a risk multiplier of 0.5 to 0.2610 per person at a risk multiplier of 3.0.

This increase is associated with the growing number of cancers shifted toward earlier stages and the corresponding improvements in modeled survival and quality-adjusted survival.

Although the incremental benefits of MCED screening increase, the absolute LY and QALY outcomes under both screening strategies decline as cancer incidence increases.

Therefore, elevated cancer risk does not improve population health. Instead, it increases the potential incremental benefit of introducing MCED screening relative to usual care within the same risk scenario.

The relationship between baseline risk and incremental QALYs is nonlinear, reflecting changes in population dynamics, diagnosis timing, and cancer-related health outcomes.

#### Cost-effectiveness Across Risk Scenarios

![ICER by baseline cancer risk](figures/risk_icer.png)

*Figure 22. Incremental cost-effectiveness ratios across eight baseline cancer risk scenarios. Horizontal dashed lines represent willingness-to-pay thresholds of $50,000, $100,000, and $150,000 per QALY. The vertical dotted line represents the base-case incidence level. Negative ICER values indicate dominant scenarios when incremental QALYs are positive.*

| Risk Multiplier | Incremental Cost ($) | Incremental QALY | ICER ($/QALY) |
|---:|---:|---:|---:|
| 0.50 | 11,471.01 | 0.0584 | 196,354.78 |
| 0.75 | 9,248.74 | 0.0859 | 107,712.89 |
| 1.00 | 7,202.36 | 0.1113 | 64,697.67 |
| 1.25 | 5,315.84 | 0.1350 | 39,386.41 |
| 1.50 | 3,574.70 | 0.1569 | 22,776.23 |
| 2.00 | 477.45 | 0.1965 | 2,430.05 |
| 2.50 | −2,179.66 | 0.2309 | Dominant |
| 3.00 | −4,470.49 | 0.2610 | Dominant |

The cost-effectiveness of MCED screening improves consistently as baseline cancer risk increases across the evaluated scenarios.

At a risk multiplier of 0.5, the estimated ICER is $196,354.78 per QALY gained.

The ICER decreases to $64,697.67 per QALY in the base-case scenario and to $22,776.23 per QALY at a risk multiplier of 1.5.

At a risk multiplier of 2.0, the ICER decreases further to $2,430.05 per QALY gained.

At risk multipliers of 2.5 and 3.0, MCED screening is dominant because it produces both lower healthcare costs and greater expected health benefits.

At risk multipliers of 2.5 and 3.0, the ICER becomes negative because incremental healthcare costs are negative while incremental QALYs remain positive. These scenarios are classified as dominant in the results table, while their numerical ICER values are retained in Figure 22 to illustrate the continuous trend across risk scenarios.

The observed improvement in cost-effectiveness results from the combined effects of decreasing incremental healthcare costs and increasing incremental QALYs.

These results support the research hypothesis that MCED screening becomes more cost-effective as baseline cancer risk increases under the specified model assumptions.

#### Cost-effectiveness Plane

![Cost-effectiveness plane by risk scenario](figures/risk_ce_plane.png)

*Figure 23. Incremental healthcare costs and QALYs across baseline cancer risk scenarios.*

As baseline cancer risk increases, the simulated outcomes move toward the lower-right region of the cost-effectiveness plane.

At lower cancer risk levels, MCED screening produces relatively small health benefits while requiring substantial additional healthcare expenditure.

The base-case scenario lies below the $100,000/QALY willingness-to-pay threshold but above the $50,000/QALY threshold.

At a risk multiplier of 1.25, MCED screening becomes cost-effective at both thresholds.

At risk multipliers of 2.5 and 3.0, the simulated outcomes enter the lower-right quadrant, indicating positive incremental QALYs and negative incremental healthcare costs.

The cost-effectiveness plane therefore provides a combined representation of the economic and health-related consequences of increasing baseline cancer risk.


### 7.6 Critical Risk Threshold Results

The ICER-based bisection method is applied to estimate critical cancer risk multipliers at three willingness-to-pay thresholds and one cost-saving boundary.

| WTP Threshold ($/QALY) | Initial Search Interval | Estimated Risk Threshold |
|---:|---:|---:|
| 150,000 | 0.50–0.75 | 0.6040 |
| 100,000 | 0.75–1.00 | 0.7847 |
| 50,000 | 1.00–1.25 | 1.1313 |
| 0 (Cost neutrality) | 2.00–2.50 | 2.0845 |

The corresponding simulated outcomes are:

| WTP Threshold ($/QALY) | Incremental Cost ($) | Incremental QALY | ICER ($/QALY) |
|---:|---:|---:|---:|
| 150,000 | 10,524.05 | 0.070090 | 150,150 |
| 100,000 | 8,954.84 | 0.089510 | 100,043 |
| 50,000 | 6,192.23 | 0.123961 | 49,953 |
| 0 | −0.14 | 0.202627 | −0.69 |

The estimated ICER values are close to their corresponding willingness-to-pay thresholds.

Small differences arise because the bisection method terminates when the risk interval width is no greater than 0.001, rather than requiring the ICER to equal the target threshold exactly.

These estimates represent approximate model-based thresholds rather than clinically validated screening eligibility criteria.

#### Interpretation of Critical Risk Thresholds

At a willingness-to-pay threshold of $150,000 per QALY, MCED screening reaches the estimated cost-effectiveness boundary at approximately 0.604 times the baseline cancer incidence.

At a threshold of $100,000 per QALY, the corresponding critical risk multiplier is approximately 0.785.

At the more restrictive threshold of $50,000 per QALY, the estimated critical risk multiplier increases to approximately 1.131.

The estimated cost-neutral risk multiplier is approximately 2.0845. At this point, incremental healthcare costs approach zero while incremental QALYs remain positive.

These results demonstrate that more restrictive economic thresholds require higher baseline cancer incidence levels under the current model assumptions.

The bisection method provides more precise threshold estimates beyond the eight predefined risk scenarios by repeatedly evaluating the complete simulation at intermediate risk levels.


### 7.7 Overall Discussion

The risk scenario analysis demonstrates that baseline cancer incidence is an important determinant of the modeled cost-effectiveness of MCED screening.

Across the evaluated risk multipliers, increasing cancer incidence produces three major effects:

- An increase in the number of cancers shifted toward earlier diagnosis stages.
- An increase in expected cancer treatment cost savings.
- An increase in incremental life years and quality-adjusted life years.

The combination of these effects substantially improves the economic value of MCED screening.

The estimated ICER decreases from $196,354.78 per QALY in the lowest-risk scenario to $2,430.05 per QALY at twice the baseline incidence.

At higher risk levels, MCED screening becomes a dominant strategy, producing both additional health benefits and net healthcare cost savings.

The threshold analysis further demonstrates that the minimum cancer incidence level required for MCED screening to be cost-effective depends on the selected willingness-to-pay threshold.

These results suggest that risk-based screening strategies may improve the allocation of screening resources. However, translating these findings into clinical screening recommendations requires additional evidence regarding specific risk factors, cancer-specific incidence patterns, competing mortality, screening performance, and population eligibility.

### 7.8 Implementation Limitations

The baseline cancer risk analysis introduces several additional assumptions.

| Model Component | Implementation Limitation |
|---|---|
| Risk multiplier | A uniform multiplier is applied to all cancer types, age groups, and stages. |
| Risk scenario selection | The selected risk multipliers are hypothetical and do not represent specific clinical subpopulations. |
| Cancer-specific risk | Different risk factors may influence individual cancer types to different degrees, which is not explicitly modeled. |
| Competing mortality | Background mortality remains unchanged across risk scenarios. |
| Cancer progression | Cancer dwell times and stage-shift probabilities remain unchanged despite changes in cancer incidence. |
| Screening performance | MCED sensitivity, specificity, and adherence are assumed to remain constant across risk levels. |
| Overdiagnosis | Undiagnosed cancer prevalence among background deaths is fixed at 5% across all scenarios. |
| Health outcomes | Survival and utility parameters are not adjusted for risk-specific comorbidities. |
| Cohort accounting | The risk analysis inherits the original approximation of competing diagnosis and mortality events. |
| Stage-shift rounding | Unnormalized stage-shift probabilities produce small differences in cumulative ordinary cancer diagnosis counts. |
| Threshold estimation | ICER-based bisection requires positive incremental QALYs and assumes continuity within the selected search interval. Threshold estimates are subject to numerical tolerance. |
| Parameter uncertainty | The analysis evaluates deterministic incidence scenarios without quantifying uncertainty in all model parameters. |
| Clinical interpretation | Risk thresholds represent conditional model-based estimates rather than validated eligibility criteria for MCED screening. |

In particular, real-world high-risk populations may experience elevated non-cancer mortality, which could reduce the long-term health benefits associated with early cancer detection.

Consequently, the current analysis should be interpreted as an isolated investigation of cancer incidence rather than a complete representation of specific high-risk populations.

Despite these limitations, the model provides a transparent and reproducible computational framework for evaluating how changes in baseline cancer incidence influence the economic and health outcomes of MCED screening.

### 7.9 Conclusion

The baseline cancer risk analysis supports the hypothesis that MCED screening becomes more cost-effective as baseline cancer incidence increases under the specified model assumptions.

Across the evaluated scenarios, incremental healthcare costs decrease while incremental health benefits increase.

The estimated critical risk multipliers are approximately 0.604, 0.785, and 1.131 at willingness-to-pay thresholds of $150,000, $100,000, and $50,000 per QALY, respectively.

MCED screening reaches the estimated cost-saving boundary at approximately 2.084 times the baseline cancer incidence, with positive incremental QALYs.

These findings illustrate the potential economic value of risk-based MCED screening and demonstrate how a modular computational model can be extended beyond its original base-case evaluation to investigate additional research questions.


## 8. Model Validation and Testing

### 8.1 Unit Testing

Unit testing is performed using the Python `pytest` framework to verify the correctness of individual computational functions.

The tests are implemented in `tests/test_functions.py`.

A total of 23 unit tests evaluate the following model components:

| Model Component | Validation Criteria | Number of Tests |
|---|---|---:|
| Usual care model | Cancer incidence, background mortality, and population updates | 3 |
| Economic evaluation | Discounting calculations | 2 |
| Interception model | Slip-rate calculations, probability bounds, and probability conservation | 4 |
| Survival model | Exponential survival, lead-time survival, and overdiagnosis survival | 4 |
| Health outcomes | Pre-diagnosis life years and screening-related disutility | 2 |
| Cost-effectiveness | ICER, dominance, and incremental net monetary benefit | 4 |
| Baseline cancer risk | Incidence adjustment, input preservation, and invalid parameter handling | 4 |
| **Total** | | **23** |

All unit tests passed successfully.

```text
23 passed in 0.03s
```

The unit tests use controlled input values with analytically determined expected outputs.

These tests verify that the implemented functions behave consistently with their specified mathematical definitions.

### 8.2 Integration Testing and Model Validation

Integration testing evaluates whether the individual computational modules operate consistently when combined into the complete MCED cost-effectiveness model.

The integration tests are implemented in `tests/test_simulation.py`.

All eight baseline cancer risk scenarios are evaluated.

A module-scoped `pytest` fixture is used to execute each risk scenario once and reuse the resulting simulation outputs across multiple tests, reducing redundant calculations.

#### Validation Criteria

| Validation Category | Number of Tests | Result |
|---|---:|---|
| Population conservation and validity | 4 | Passed |
| MCED diagnosis validity | 3 | Passed |
| Economic consistency | 3 | Passed |
| Health outcome validity | 3 | Passed |
| Cost-effectiveness consistency | 2 | Passed |
| Base-case reproducibility | 1 | Passed |
| Risk scenario regression checks | 4 | Passed |
| **Total** | **20** | **Passed** |

Population validation confirms that the modeled population accounting is internally consistent and that annual population counts remain non-negative across all evaluated risk scenarios.

Diagnosis validation confirms that MCED screening does not shift cancer diagnoses toward more advanced stages or later diagnosis ages and that shifted diagnoses comply with the specified screening age restrictions.

Economic validation confirms that total healthcare costs equal the sum of their individual cost components and that treatment cost summaries remain internally consistent.

Health outcome validation confirms that discounted QALYs do not exceed discounted life years and that the individual health outcome components are aggregated correctly.

Cost-effectiveness validation verifies the calculation of incremental costs, incremental QALYs, and ICER.

Regression tests confirm that the reorganized simulation reproduces the established base-case outcomes at the specified numerical precision.

Additional regression checks preserve the observed risk-related trends under the current model assumptions. These trends are not treated as universal mathematical requirements and may change if the model assumptions are modified.

#### Overall Testing Results

The complete test suite is executed using:

```bash
python3 -m pytest tests/ -v
```

The testing results are:

```text
43 passed in 22.04s
```

| Test Category | Passed | Total |
|---|---:|---:|
| Unit tests | 23 | 23 |
| Integration tests | 20 | 20 |
| **Overall** | **43** | **43** |

The successful execution of all tests demonstrates computational consistency across the evaluated functions and risk scenarios.

However, passing these tests does not establish the clinical validity of the model assumptions or the accuracy of predicted real-world screening outcomes.

In particular, population conservation does not independently guarantee conservation of ordinary cancer diagnoses when rounded stage-shift probabilities are retained without normalization.

The validation process therefore focuses on implementation correctness, internal consistency, and reproducibility rather than external clinical validation.

### 8.3 Computational Efficiency

#### Execution Time

The computational performance of the baseline cancer risk analysis is measured using Python's `time.perf_counter()` function.

Execution time is recorded separately for input loading and precomputation, risk scenario simulation, figure generation, and threshold estimation.


| Computational Task | Execution Time (s) |
|---|---:|
| Input loading and precomputation | 0.2858 |
| Eight risk scenarios | 21.7388 |
| Average time per scenario | 2.7174 |
| Figure generation | 0.6660 |
| Threshold estimation | 121.7429 |
| Total execution time | 144.4393 |

The eight predefined risk scenarios are completed in approximately 21.74 seconds, with an average execution time of 2.72 seconds per scenario.

Threshold estimation accounts for most of the total execution time because each bisection iteration requires a complete simulation at a new risk multiplier.

The reported execution times represent a single local execution and may vary across computing environments. Small differences between the sum of individual execution times and the total runtime arise from additional reporting and file export operations.

#### Computational Complexity

The computational complexity of the model is analyzed using the following variables:

| Symbol | Description |
|---|---|
| $N$ | Initial cohort size |
| $A$ | Number of annual simulation cycles |
| $C$ | Number of cancer categories |
| $S$ | Number of cancer stages |
| $K$ | Maximum number of discrete time-shift intervals |
| $B$ | Number of random samples per time-shift distribution |
| $D$ | Number of diagnosis records |
| $R$ | Number of risk scenarios |
| $T_{sim}$ | Computational cost of one complete simulation |

The estimated time complexities of the major model components are summarized below.

| Model Component | Estimated Time Complexity |
|---|---|
| Usual care simulation | $O(ACS)$ |
| Time-shift precomputation | $O(CS^3B)$ |
| MCED diagnosis redistribution | $O(ACS^2K)$ |
| Screening cost calculation | $O(A)$ |
| Cancer treatment cost calculation | $O(D)$ |
| Post-diagnosis health outcome calculation | $O(DA)$ |
| Risk scenario analysis | $O(RT_{sim})$ |
| Bisection threshold estimation | $O(T_{sim}\log(W/\epsilon))$ |

Here, $W$ represents the initial bisection search interval width, and $\epsilon$ represents the numerical tolerance.

These estimates describe the principal computational loops rather than a complete implementation-level complexity analysis. Screening categories and treatment duration are treated as fixed parameters.

#### Cohort-based Computation

The model tracks expected population counts rather than individual patient trajectories.

Cancer diagnoses are aggregated by age, cancer type, and cancer stage. Consequently, the usual care simulation requires iteration over annual cycles, cancer categories, and cancer stages rather than over every individual in the initial cohort.

The principal computational cost is therefore determined by the model dimensions rather than directly by the initial cohort size.

This approach allows large hypothetical populations to be evaluated without explicitly simulating individual patient histories.

#### Precomputation and Reuse

Empirical time-shift distributions and same-stage detection probabilities are calculated once during input initialization.

These quantities are reused across all baseline cancer risk scenarios and subsequent threshold evaluations because they do not depend on the incidence multiplier.

Precomputation reduces redundant calculations and ensures that different risk scenarios use consistent screening-related probability distributions.

Similarly, module-scoped fixtures are used during integration testing to avoid repeatedly executing identical simulations.

No direct performance comparison with a non-precomputed implementation is conducted. Therefore, the computational advantages are described in terms of algorithmic structure rather than measured speedup.

#### Overall Assessment

The current implementation provides a computationally practical framework for evaluating MCED cost-effectiveness across multiple cancer risk scenarios.

The combination of cohort-based computation, precomputed probability distributions, modular simulation functions, and bisection-based threshold estimation enables systematic evaluation of economic and health outcomes without requiring individual-level simulation.

All 43 unit and integration tests passed successfully, supporting the internal consistency and reproducibility of the implemented computational framework.


## 9. Installation and Usage

### 9.1 Requirements

The project is implemented in Python and uses the following external packages:

| Package | Purpose |
|---|---|
| `matplotlib` | Visualization of simulation results |
| `pytest` | Unit and integration testing |

Additional computational operations are implemented using the Python standard library.

### 9.2 Installation

Clone the GitHub repository:

```bash
git clone https://github.com/wenxin-tang/MCED-Cost-Effectiveness-Analysis.git
cd MCED-Cost-Effectiveness-Analysis
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
python -m pip install matplotlib pytest
```

All subsequent commands should be executed from the project root directory.

### 9.3 Running the Base-case Simulation

To execute the original base-case cost-effectiveness model:

```bash
python main.py
```

The program reports:

- Cancer diagnoses and stage distributions.
- Stage-shifted and overdiagnosed cancer cases.
- MCED detection and diagnostic events.
- Discounted screening, diagnostic workup, and treatment costs.
- Discounted life years and QALYs.
- Incremental costs, incremental QALYs, and ICER.

The corresponding figures are saved in `docs/figures/`.

### 9.4 Running the Baseline Cancer Risk Analysis

To evaluate the cost-effectiveness of MCED screening across different baseline cancer incidence levels:

```bash
python risk_analysis.py
```

The program evaluates eight predefined risk scenarios, estimates four critical risk thresholds using the bisection method, generates figures, and reports computational performance.

The numerical results are saved in:

```text
results/risk_analysis.csv
results/risk_thresholds.csv
```

The corresponding figures are saved in `docs/figures/`.

### 9.5 Customizing Risk Scenarios

The baseline cancer risk scenarios can be modified through the `risk_multipliers` list in `risk_analysis.py`.

Alternatively, the modular simulation framework allows individual risk scenarios to be evaluated directly:

```python
from simulation import load_inputs, run_simulation

inputs = load_inputs()

results = run_simulation(
    inputs,
    risk_multiplier=1.5
)

print(results["cea_results"])
```

The example evaluates the cost-effectiveness of MCED screening when cancer incidence rates are increased to 1.5 times their baseline values.

The original incidence dataset remains unchanged.

### 9.6 Running Tests

To execute all unit and integration tests:

```bash
python -m pytest tests/ -v
```

To execute only unit tests:

```bash
python -m pytest tests/test_functions.py -v
```

To execute only integration tests:

```bash
python -m pytest tests/test_simulation.py -v
```

The complete test suite contains 43 tests.

### 9.7 Project Structure

```text
MCED-Cost-Effectiveness-Analysis/
├── data/
│   ├── baseline_utility.csv
│   ├── cancer_utility.csv
│   ├── dwell_time.csv
│   ├── incidence.csv
│   ├── mortality.csv
│   ├── sensitivity.csv
│   ├── stage_shift.csv
│   ├── survival.csv
│   ├── treatment_cost.csv
│   ├── usual_care_screening.csv
│   └── workup_cost.csv
├── docs/
│   ├── figures/
│   └── documentation.md
├── results/
│   ├── risk_analysis.csv
│   └── risk_thresholds.csv
├── tests/
│   ├── test_functions.py
│   └── test_simulation.py
├── config.py
├── cost.py
├── cost_effectiveness.py
├── health.py
├── interception.py
├── load_data.py
├── main.py
├── MCED.py
├── README.md
├── risk_analysis.py
├── simulation.py
├── survival.py
├── usual_care.py
└── visualization.py
```

### 9.8 Module Responsibilities

| Module | Responsibility |
|---|---|
| `config.py` | Model parameters and simulation settings |
| `cost.py` | Screening, diagnostic workup, and cancer treatment costs |
| `cost_effectiveness.py` | ICER and incremental net monetary benefit |
| `health.py` | Life years, QALYs, and screening-related disutility |
| `interception.py` | Interception probabilities and same-stage detection |
| `load_data.py` | Loading and organizing input datasets |
| `main.py` | Base-case simulation and reporting |
| `MCED.py` | Stage shifts, time shifts, overdiagnosis, and MCED detection estimation |
| `risk_analysis.py` | Risk scenario analysis and critical threshold estimation |
| `simulation.py` | Reusable cost-effectiveness simulation framework |
| `survival.py` | Diagnosis records and post-diagnosis survival |
| `usual_care.py` | Baseline cancer diagnoses and population dynamics |
| `visualization.py` | Generation of simulation figures |

### 9.9 Reproducibility

A fixed random seed of 15 is used to construct the empirical time-shift distributions.

These distributions are reused across risk scenarios to ensure consistent screening-related inputs.

The simulation tracks expected cohort-level population counts rather than individual patient trajectories.

The reported results can be reproduced using the provided input datasets, model parameters, and Python scripts, subject to numerical precision, package versions, and computing environment differences.




## 10. References

### 10.1 Primary References

1. Kansal, A. R., et al. (2024). Cost-effectiveness of a multicancer early detection test in the US. *The American Journal of Managed Care, 30*(12), e352–e358.  
   https://doi.org/10.37765/ajmc.2024.89643

2. Raoof, S., et al. (2025). Impact of population cancer risk on the cost-effectiveness of multicancer early detection testing in the United States. *Cancer Epidemiology, Biomarkers & Prevention, 34*(11), 2085–2094.  
   https://doi.org/10.1158/1055-9965.EPI-25-0610

3. Tafazzoli, A., et al. (2022). The potential value-based price of a multi-cancer early detection genomic blood test to complement current single cancer screening in the USA. *PharmacoEconomics, 40*, 1107–1117.  
   https://doi.org/10.1007/s40273-022-01181-3

### 10.2 Screening and Detection Models

4. Hubbell, E., et al. (2021). Modeled reductions in late-stage cancer with a multi-cancer early detection test. *Cancer Epidemiology, Biomarkers & Prevention, 30*(3), 460–468.  
   https://doi.org/10.1158/1055-9965.EPI-20-1134

5. Klein, E. A., et al. (2021). Clinical validation of a targeted methylation-based multi-cancer early detection test using an independent validation set. *Annals of Oncology*.  
   https://doi.org/10.1016/j.annonc.2021.05.806

6. Hackshaw, A., et al. (2021). Estimating the population health impact of a multi-cancer early detection genomic blood test to complement existing screening in the US and UK. *British Journal of Cancer*.  
   https://doi.org/10.1038/s41416-021-01498-4

7. Schrag, D., et al. (2023). Blood-based tests for multicancer early detection (PATHFINDER): A prospective cohort study. *The Lancet*.  
   https://doi.org/10.1016/S0140-6736(23)01700-2

### 10.3 Population Mortality and Health Utility

8. Arias, E., Heron, M., & Xu, J. (2017). United States life tables, 2014. *National Vital Statistics Reports, 66*. National Center for Health Statistics.  
   https://pubmed.ncbi.nlm.nih.gov/29155687/

9. Janssen, B., & Szende, A. (2014). Population norms for the EQ-5D. In *Self-Reported Population Health: An International Perspective Based on EQ-5D*. Springer.  
   https://doi.org/10.1007/978-94-007-7596-1_3

### 10.4 Data and Computational Resources

10. National Cancer Institute. Surveillance, Epidemiology, and End Results (SEER) Program.  
    https://seer.cancer.gov/

11. GRAIL Bio. Hubbell CEBP Interception Model: Supplementary computational implementation.  
    https://github.com/grailbio-publications/Hubbell_CEBP_InterceptionModel

### 10.5 Reference Contributions

| Reference | Contribution to This Project |
|---|---|
| Kansal et al. (2024) | Primary economic model, incidence, stage shifts, dwell times, screening parameters, treatment costs, and survival estimates |
| Raoof et al. (2025) | Research motivation for baseline cancer risk analysis |
| Tafazzoli et al. (2022) | Supplementary cancer utility multipliers and economic modeling methodology |
| Hubbell et al. (2021) | Interception modeling and cancer detection probabilities |
| Klein et al. (2021) | MCED test sensitivity, specificity, and cancer signal origin performance |
| Hackshaw et al. (2021) | Supporting methodology for conventional screening and diagnostic workup costs |
| Schrag et al. (2023) | Supporting evidence for false-positive diagnostic pathways |
| Arias et al. (2017) | General population background mortality |
| Janssen and Szende (2014) | Age-specific population health utility |
| SEER Program | Underlying source of published cancer incidence and survival estimates |
| Hubbell Interception Model repository | Reference computational implementation for the interception algorithm |

The current project uses published model parameters and supplementary data together with explicitly documented computational approximations.

The incidence and survival inputs are primarily obtained from published supplementary tables rather than independently estimated from individual-level SEER records.

All numerical simulation results and figures presented in this documentation are generated by the current Python implementation.
