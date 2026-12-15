# Gym Management System — Software Requirements & API Design

| Version | Year | Document type | Modules |
|:---:|:---:|---|---|
| v1.0 | 2026 | SRS: Requirements Analysis · Database Design · API Contracts | Accounts · Subscriptions · Workouts · Schedules |

---

## Table of Contents

- [Document Conventions](#document-conventions)
- [1. Project Overview](#1-project-overview)
- [2. Related Work](#2-related-work)
- [3. Project Scope](#3-project-scope)
- [4. Actors](#4-actors)
- [5. Functional Requirements](#5-functional-requirements)
- [6. Business Rules](#6-business-rules)
- [7. Database Design](#7-database-design)
- [8. State Transitions](#8-state-transitions)
- [9. Permissions Matrix](#9-permissions-matrix)
- [10. API Endpoints (40)](#10-api-endpoints-40)
- [11. API Contracts and Constraints](#11-api-contracts-and-constraints)

---

## Document Conventions

| Prefix | Meaning | Defined in |
|---|---|---|
| `ACT-xx` | Actor | [Section 4](#4-actors) |
| `FR-<MODULE>-xx` | Functional requirement | [Section 5](#5-functional-requirements) |
| `BR-xx` | Business rule | [Section 6](#6-business-rules) |
| `AUTH` `ACC` `SPC` `SUB` `TRN` `MSR` `RTN` `PRF` `SCH` `STAT` `-xx` | API endpoint | [Sections 10](#10-api-endpoints-40) and [11](#11-api-contracts-and-constraints) |

| Symbol | Meaning |
|:---:|---|
| **M** | Must Have |
| **S** | Should Have |
| **C** | Could Have |
| ✅ | Allowed |
| ❌ | Not allowed |
| **Own** | Own data only |
| **Assigned** | Trainees assigned to the coach only |

- All API paths are prefixed with `/api/v1/`.
- All endpoints except `AUTH-01` and `AUTH-05` require `Authorization: Bearer <access>`.
- **Language note:** this is an English rendering of the Arabic source document. Arabic strings inside JSON examples and in the `API message` columns are literal API values and sample data, kept exactly as in the source.

---

## 1. Project Overview

### 1.1 Project Description

An electronic system for managing sports gyms that unifies administrative and training operations in one central platform, covering the management of users, subscriptions, coaches, training routines, body measurements, and athletic performance tracking. The system is built on **RESTful APIs** that allow integration with web and mobile applications.

### 1.2 Problem Statement

> Trainee data, training routines, and subscriptions are scattered across multiple sources, which makes it difficult to follow up on administrative and training operations, control user permissions, distribute trainees among coaches, and keep historical records of athletic performance.

### 1.3 Project Objectives

1. Unify user data in a central database.
2. Organize subscription, renewal, and cancellation operations.
3. Organize the distribution of trainees among coaches.
4. Manage training routines and their versions.
5. Track athletic performance and body measurements.
6. Manage access hours by gender.
7. Control data access permissions.
8. Provide administrative statistics.

---

## 2. Related Work

| System | Area of Focus | Adopted Features | Implementation in Our System |
|---|---|---|---|
| **Gymdesk** (gymdesk.com) | Gym and membership management | Account and subscription management, renewal, and reports | Managing the subscription life cycle, historical records, and administrative statistics |
| **ABC Trainerize** (trainerize.com) | Personal training and training routines | Assigning trainees to coaches and creating custom routines | Managing the coach–trainee relationship, creating routines, and keeping their previous versions |
| **Hevy** (hevyapp.com) | Exercise logging and performance tracking | Logging weights, sets, and reps, and following progress | Separating target exercises from actual performance, and keeping a historical performance record |

---

## 3. Project Scope

| ✅ In Scope | ❌ Out of Scope |
|---|---|
| Authentication and Authorization | Electronic Payments |
| Account Management | Financial Accounting |
| Subscription Management | Multiple Subscription Plans |
| Coach Assignment | Subscription Freezing |
| Coach Capacity Management | Appointment Booking |
| Body Measurements | Attendance Tracking |
| Workout Routine Management | Employee Payroll |
| Workout Versioning | Equipment Management |
| Exercise Management | Nutrition Management |
| Performance Tracking | Internal Messaging |
| Access Hours Management | Coach Rating System |
| Administrative Statistics | |

---

## 4. Actors

| ID | Actor | Responsibilities | Restrictions |
|---|---|---|---|
| `ACT-01` | **Gym Owner** | Manages reception staff, manages access hours, follows statistics and coach data. | Does not manage subscriptions, and does not view trainees' personal, health, or training information. |
| `ACT-02` | **Gym Staff** (receptionist) | Manages trainee and coach accounts, subscriptions, assignments, measurements, and access hours. | Does not manage other staff or training routines, and does not view performance logs. |
| `ACT-03` | **Coach** | Manages training routines and follows performance and measurements for the trainees assigned to them. | Does not view other coaches' trainees or trainees' contact data, and does not manage subscriptions. |
| `ACT-04` | **Trainee** | Views subscription, coach, routine, and measurements, and records athletic performance. | Does not view others' data, does not edit routines, and does not manage subscriptions. |
| `ACT-05` | **System Clock** | Executes time-based operations: monitoring the end of the renewal grace period and releasing seats reserved with coaches. | Automated actor with no user interface. |

---

## 5. Functional Requirements

### 5.1 Authentication

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-AUTH-01` | Log in using phone number and password. | M |
| `FR-AUTH-02` | Log out from the current device. | M |
| `FR-AUTH-03` | Change own password. | M |
| `FR-AUTH-04` | Reset a staff member's password by the owner. | M |
| `FR-AUTH-05` | Reset a trainee's or coach's password by staff. | M |
| `FR-AUTH-06` | Replace the temporary password on first login. | M |

### 5.2 Account Management

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-ACC-01` | Create a reception staff account by the owner. | M |
| `FR-ACC-02` | Edit reception staff data by the owner. | M |
| `FR-ACC-03` | View reception staff accounts by the owner. | M |
| `FR-ACC-04` | Deactivate a reception staff account by the owner. | M |
| `FR-ACC-05` | Reactivate a reception staff account by the owner. | M |
| `FR-ACC-06` | Create a trainee account by staff. | M |
| `FR-ACC-07` | Create a coach account by staff. | M |
| `FR-ACC-08` | Edit trainee and coach data by staff. | M |
| `FR-ACC-09` | View trainee and coach accounts by staff. | M |
| `FR-ACC-10` | Deactivate trainee and coach accounts by staff. | M |
| `FR-ACC-11` | Reactivate trainee and coach accounts by staff. | M |
| `FR-ACC-12` | Set coach specializations and update the coach's professional profile by staff. | S |

### 5.3 Subscription Management

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-SUB-01` | Create a new subscription by reception staff. | M |
| `FR-SUB-02` | Renew a trainee's subscription by reception staff. | M |
| `FR-SUB-03` | Cancel an active subscription by reception staff. | M |
| `FR-SUB-04` | Staff views subscription details and status. | M |
| `FR-SUB-05` | Staff views previous subscription history. | M |
| `FR-SUB-06` | Trainee views their subscription details and status. | M |
| `FR-SUB-07` | Trainee views their previous subscription history. | S |

### 5.4 Coach Assignment

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-TRN-01` | Assign a coach to a trainee by staff. | M |
| `FR-TRN-02` | Change the coach responsible for a trainee by staff. | M |
| `FR-TRN-03` | Staff views the available capacity of each coach. | M |
| `FR-TRN-04` | Coach views the trainees assigned to them. | M |
| `FR-TRN-05` | Coach views the permitted data of trainees. | M |
| `FR-TRN-06` | Trainee views their current coach's data. | M |
| `FR-TRN-07` | Remove the coach assignment automatically after the renewal grace period ends. | M |

### 5.5 Body Measurements

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-MSR-01` | Record body measurements by staff. | M |
| `FR-MSR-02` | Correct body measurements by staff. | M |
| `FR-MSR-03` | Staff views the measurement history. | M |
| `FR-MSR-04` | Coach views the measurements of trainees assigned to them. | M |
| `FR-MSR-05` | Trainee views their current and previous measurements. | M |

### 5.6 Workout Routine Management

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-RTN-01` | Coach creates a training routine for a trainee. | M |
| `FR-RTN-02` | Edit the training routine by the coach. | M |
| `FR-RTN-03` | Set the number of weekly rest days. | M |
| `FR-RTN-04` | Add training sessions and order them. | M |
| `FR-RTN-05` | Add exercises to training sessions. | M |
| `FR-RTN-06` | Set target sets, reps, and weights. | M |
| `FR-RTN-07` | Add notes and rest duration between sets. | S |
| `FR-RTN-08` | Coach views the current training routine. | M |
| `FR-RTN-09` | Coach views previous versions. | M |
| `FR-RTN-10` | Trainee views their current routine. | M |
| `FR-RTN-11` | Trainee views previous versions. | M |

### 5.7 Performance Tracking

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-PRF-01` | Trainee records actual exercise performance. | M |
| `FR-PRF-02` | Trainee edits their performance record on the day it was recorded. | M |
| `FR-PRF-03` | Trainee views their athletic performance history. | M |
| `FR-PRF-04` | Coach views the performance of trainees assigned to them. | M |

### 5.8 Access Hours

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-SCH-01` | Add access hour slots by the owner or staff. | M |
| `FR-SCH-02` | Edit access hour slots by the owner or staff. | M |
| `FR-SCH-03` | Activate and deactivate access hour slots by the owner or staff. | M |
| `FR-SCH-04` | Owner, staff, and coach view the full access schedule. | M |
| `FR-SCH-05` | Trainee views the access hours for their gender. | M |

### 5.9 Administrative Statistics

| ID | Functional Requirement | Priority |
|---|---|:---:|
| `FR-STAT-01` | Owner views the number of subscriptions during a given period. | M |
| `FR-STAT-02` | Owner views the subscription renewal rate. | M |
| `FR-STAT-03` | Owner views coach data. | M |
| `FR-STAT-04` | Owner views the number of trainees for each coach. | M |
| `FR-STAT-05` | Owner views the average number of trainees per coach. | S |
| `FR-STAT-06` | Owner views subscription counts by status. | S |

---

## 6. Business Rules

### 6.1 Authentication & Accounts

| ID | Business Rule | Related FR |
|---|---|---|
| `BR-01` | Each account has one fixed role that cannot be changed after creation. | FR-ACC-01, FR-ACC-06, FR-ACC-07 |
| `BR-02` | The phone number is unique across the system. | FR-ACC-01, FR-ACC-06, FR-ACC-07, FR-ACC-08 |
| `BR-03` | First name, last name, phone, and gender are mandatory fields for all users. | FR-ACC-01, FR-ACC-06, FR-ACC-07 |
| `BR-04` | The system has only one owner account. | FR-ACC-01 |
| `BR-05` | Birth date is mandatory for the trainee, and age is calculated automatically. | FR-ACC-06 |
| `BR-06` | A coach may have several specializations. | FR-ACC-12 |
| `BR-07` | Accounts are deactivated without being permanently deleted. | FR-ACC-04, FR-ACC-10 |
| `BR-08` | A coach who has trainees cannot be deactivated before they are redistributed. | FR-ACC-10 |
| `BR-09` | Deactivating a trainee removes their coach assignment, and the assignment is not restored automatically on reactivation. | FR-ACC-10, FR-ACC-11 |
| `BR-10` | The user is required to change the temporary password on first login. | FR-AUTH-06 |
| `BR-11` | The new password is at least eight characters and differs from the current one. | FR-AUTH-03, FR-AUTH-06 |
| `BR-12` | The account is locked for 15 minutes after five consecutive failed login attempts. | FR-AUTH-01 |
| `BR-13` | A password reset or account deactivation invalidates all existing login tokens (JWT). | FR-AUTH-04, FR-AUTH-05, FR-ACC-04, FR-ACC-10 |
| `BR-14` | The Access Token expires after 30 minutes and is renewed using the Refresh Token. | FR-AUTH-01 |
| `BR-15` | Login from multiple devices is allowed, and logout ends only the current device's token. | FR-AUTH-01, FR-AUTH-02 |

### 6.2 Subscriptions

| ID | Business Rule | Related FR |
|---|---|---|
| `BR-16` | Creating a subscription requires an active trainee account. | FR-SUB-01 |
| `BR-17` | The subscription duration is one calendar month. | FR-SUB-01, FR-SUB-02 |
| `BR-18` | The subscription starts on its creation date, immediately after the payment is received outside the system. | FR-SUB-01, FR-SUB-02 |
| `BR-19` | The subscription end date is calculated automatically. | FR-SUB-01, FR-SUB-02 |
| `BR-20` | A trainee does not have more than one active subscription. | FR-SUB-01, FR-SUB-02 |
| `BR-21` | Early renewal and creating future subscriptions are not allowed. | FR-SUB-02 |
| `BR-22` | Renewal creates a new subscription record while keeping the previous record. | FR-SUB-02, FR-SUB-05 |
| `BR-23` | Subscription status is calculated automatically and is limited to `ACTIVE`, `EXPIRED`, and `CANCELLED`. | FR-SUB-04, FR-SUB-06 |
| `BR-24` | Manually editing subscription dates, freezing, or extending a subscription is not allowed. | FR-SUB-01, FR-SUB-02 |
| `BR-25` | Only active subscriptions may be cancelled. | FR-SUB-03 |
| `BR-26` | Cancellation requires documenting the reason, the responsible staff member, and the cancellation date. | FR-SUB-03 |
| `BR-27` | Cancellation stops the subscription and removes the coach assignment immediately. | FR-SUB-03 |
| `BR-28` | Reverting a cancellation is not allowed, and a new subscription can be created after it. | FR-SUB-01, FR-SUB-03 |
| `BR-29` | Subscription expiry does not prevent logging in and viewing previous records. | FR-AUTH-01, FR-SUB-07 |

### 6.3 Coach Assignment

| ID | Business Rule | Related FR |
|---|---|---|
| `BR-30` | A trainee has at most one coach at a time. | FR-TRN-01, FR-TRN-02 |
| `BR-31` | A trainee without a coach is allowed. | FR-TRN-01 |
| `BR-32` | The coach must be active at the time of assignment. | FR-TRN-01, FR-TRN-02 |
| `BR-33` | The coach's and trainee's genders must match. | FR-TRN-01, FR-TRN-02, FR-ACC-08 |
| `BR-34` | The maximum number of trainees per coach is ten. | FR-TRN-01, FR-TRN-02, FR-TRN-03 |
| `BR-35` | Exceeding the maximum capacity is prevented when concurrent assignment operations are executed. | FR-TRN-01, FR-TRN-02 |
| `BR-36` | The previous coach loses access immediately when the coach is changed. | FR-TRN-02 |
| `BR-37` | The new coach gains access to the trainee's previous routines, measurements, and performance. | FR-TRN-02, FR-TRN-05 |
| `BR-38` | The coach does not view the trainee's contact data. | FR-TRN-05 |
| `BR-39` | The trainee keeps their place with the coach for three days after the subscription expires (renewal grace period). | FR-TRN-07 |
| `BR-40` | The trainee counts toward the coach's capacity during the renewal grace period. | FR-TRN-03, FR-TRN-07 |
| `BR-41` | The renewal grace period does not grant the permissions of an active subscription. | FR-TRN-07, FR-PRF-01 |
| `BR-42` | The coach assignment is removed automatically at the start of the fourth day if there is no renewal. | FR-TRN-07 |

### 6.4 Body Measurements

| ID | Business Rule | Related FR |
|---|---|---|
| `BR-43` | Measurements are linked to a specific subscription. | FR-MSR-01 |
| `BR-44` | At most one set of measurements per subscription. | FR-MSR-01 |
| `BR-45` | Height and weight are mandatory when entering measurements. | FR-MSR-01, FR-MSR-02 |
| `BR-46` | Reception staff are responsible for recording and correcting measurements. | FR-MSR-01, FR-MSR-02 |
| `BR-47` | The measurement history is kept and not replaced on renewal. | FR-MSR-03, FR-MSR-05 |
| `BR-48` | Viewing measurements is limited to staff, the trainee, and the current coach. | FR-MSR-03, FR-MSR-04, FR-MSR-05 |

### 6.5 Workout Management

| ID | Business Rule | Related FR |
|---|---|---|
| `BR-49` | Creating and editing routines is limited to the currently assigned coach. | FR-RTN-01, FR-RTN-02 |
| `BR-50` | A trainee has at most one current training routine. | FR-RTN-01 |
| `BR-51` | Editing a routine creates a new version while keeping previous versions. | FR-RTN-02, FR-RTN-09, FR-RTN-11 |
| `BR-52` | The routine is linked to the trainee and continues across renewals. | FR-RTN-01, FR-RTN-10 |
| `BR-53` | The number of weekly rest days ranges between 0 and 6. | FR-RTN-03 |
| `BR-54` | The coach sets the number of rest days without specifying particular weekdays. | FR-RTN-03 |
| `BR-55` | A routine contains at least one session, and each session at least one exercise. | FR-RTN-04, FR-RTN-05 |
| `BR-56` | The number of sets and reps is positive. | FR-RTN-06 |
| `BR-57` | The target weight is zero or more. | FR-RTN-06 |
| `BR-58` | Duplicating the order of sessions within a routine, or the order of exercises within a session, is prevented. | FR-RTN-04, FR-RTN-05 |
| `BR-59` | Routine edits do not affect previous performance records. | FR-RTN-02, FR-PRF-03 |

### 6.6 Performance Tracking

| ID | Business Rule | Related FR |
|---|---|---|
| `BR-60` | The trainee records only their own performance. | FR-PRF-01 |
| `BR-61` | Recording performance requires an active subscription. | FR-PRF-01 |
| `BR-62` | Recording performance is limited to exercises of the current routine. | FR-PRF-01 |
| `BR-63` | One performance record per assigned exercise per trainee per day. | FR-PRF-01 |
| `BR-64` | The system sets the execution date automatically. | FR-PRF-01 |
| `BR-65` | Editing performance is allowed only during the day it was recorded. | FR-PRF-02 |
| `BR-66` | Deleting previous performance records is not allowed. | FR-PRF-02, FR-PRF-03 |
| `BR-67` | Viewing performance is limited to the trainee and the current coach. | FR-PRF-03, FR-PRF-04 |
| `BR-68` | Rest days are advisory and do not prevent recording performance. | FR-PRF-01, FR-RTN-03 |

### 6.7 Access Hours

| ID | Business Rule | Related FR |
|---|---|---|
| `BR-69` | Access hours are defined for each day and each gender. | FR-SCH-01 |
| `BR-70` | Several time slots are allowed in one day. | FR-SCH-01 |
| `BR-71` | The start time precedes the end time. | FR-SCH-01, FR-SCH-02 |
| `BR-72` | Overlapping active slots are prevented, for the same gender or for the other gender. | FR-SCH-01, FR-SCH-02, FR-SCH-03 |
| `BR-73` | The absence of active slots means the gym is closed to that gender during the day. | FR-SCH-03, FR-SCH-05 |
| `BR-74` | Access hour edits are applied immediately after saving. | FR-SCH-02, FR-SCH-03 |
| `BR-75` | Access hours are for display only, with no booking or attendance recording. | FR-SCH-04, FR-SCH-05 |

### 6.8 Statistics

| ID | Business Rule | Related FR |
|---|---|---|
| `BR-76` | Administrative statistics are limited to the gym owner. | FR-STAT-01, FR-STAT-06 |
| `BR-77` | Statistics support monthly, quarterly, half-yearly, and yearly periods. | FR-STAT-01, FR-STAT-02, FR-STAT-06 |
| `BR-78` | The number of subscriptions is calculated by their start date within the specified period. | FR-STAT-01 |
| `BR-79` | Renewal rate = the percentage of those who renewed within one month of their first subscription ending, out of the trainees whose first subscription ended at least one month ago. | FR-STAT-02 |
| `BR-80` | Average trainees per coach = total trainees assigned to active coaches ÷ number of active coaches. | FR-STAT-05 |
| `BR-81` | The result is shown as `N/A` when the denominator is zero. | FR-STAT-02, FR-STAT-05 |
| `BR-82` | Statistics do not include trainees' personal, health, or training data. | FR-STAT-03, FR-STAT-04 |

---

## 7. Database Design

### 7.1 Database Entities

| # | Entity | Module | Main Fields |
|:---:|---|---|---|
| 01 | `User` (users) | Accounts | `id` **PK**, `first_name`, `last_name`, `phone` **UQ**, `password`, `gender`, `role`, `is_active`, `must_change_password`, `failed_login_attempts`, `locked_until`, `last_login`, `token_version` |
| 02 | `TraineeProfile` (trainee profile) | Accounts | `user_id` **PK FK**, `birth_date`, `assigned_coach_id` **FK NULL** |
| 03 | `CoachProfile` (coach profile) | Accounts | `user_id` **PK FK**, `years_of_experience`, `bio`, `photo` |
| 04 | `Specialization` (sport specializations) | Accounts | `id` **PK**, `name` **UQ**, `is_active` |
| 05 | `CoachSpecialization` (coach specializations) | Accounts | `id` **PK**, `coach_id` **FK**, `specialization_id` **FK** |
| 06 | `Subscription` (subscriptions) | Subscriptions | `id` **PK**, `trainee_id` **FK**, `start_date`, `end_date`, `cancelled_at`, `cancelled_by` **FK**, `cancellation_reason` |
| 07 | `BodyMeasurement` (body measurements) | Subscriptions | `id` **PK**, `subscription_id` **FK UQ**, `height`, `weight`, `chest`, `waist`, `arm`, `thigh`, `muscle_mass`, `body_fat_percentage` |
| 08 | `WorkoutRoutine` (training routine) | Workouts | `id` **PK**, `trainee_id` **FK**, `coach_id` **FK**, `name`, `description`, `weekly_rest_days`, `version`, `is_current` |
| 09 | `WorkoutDay` (training session) | Workouts | `id` **PK**, `routine_id` **FK**, `name`, `order` |
| 10 | `Exercise` (exercise) | Workouts | `id` **PK**, `workout_day_id` **FK**, `name`, `sets`, `reps`, `target_weight`, `rest_seconds`, `notes`, `order` |
| 11 | `ExerciseLog` (athletic performance log) | Workouts | `id` **PK**, `trainee_id` **FK**, `exercise_id` **FK**, `actual_sets`, `actual_reps`, `actual_weight`, `performed_on` |
| 12 | `AccessHour` (access hours) | Schedules | `id` **PK**, `day_of_week`, `gender`, `start_time`, `end_time`, `is_active` |

### 7.2 Common Audit Fields

The main tables inherit from an **Abstract Audit Model** that adds the fields `created_at`, `updated_at`, `created_by`, `updated_by`, except for the junction table `CoachSpecialization`. No standalone table named `AuditModel` is created.

### 7.3 Database Relationships

| Entity A | Cardinality | Entity B |
|---|:---:|---|
| `User` | 1 : 0..1 | `TraineeProfile` |
| `User` | 1 : 0..1 | `CoachProfile` |
| `CoachProfile` | 0..1 : N | `TraineeProfile` |
| `CoachProfile` | M : N | `Specialization` |
| `CoachProfile` | 1 : N | `CoachSpecialization` |
| `Specialization` | 1 : N | `CoachSpecialization` |
| `TraineeProfile` | 1 : N | `Subscription` |
| `Subscription` | 1 : 0..1 | `BodyMeasurement` |
| `TraineeProfile` | 1 : N | `WorkoutRoutine` |
| `CoachProfile` | 1 : N | `WorkoutRoutine` |
| `WorkoutRoutine` | 1 : N | `WorkoutDay` |
| `WorkoutDay` | 1 : N | `Exercise` |
| `Exercise` | 1 : N | `ExerciseLog` |
| `TraineeProfile` | 1 : N | `ExerciseLog` |

> The M : N relationship between `CoachProfile` and `Specialization` is implemented through the junction table `CoachSpecialization`, in addition to the audit relationships with `User`.

### 7.4 Database Constraints

| Rule | Database Constraint | Table |
|---|---|---|
| `BR-02` | `UNIQUE(phone)` | `User` |
| `BR-04` | `UNIQUE(role) WHERE role = 'OWNER'` | `User` |
| `BR-06` | `UNIQUE(coach_id, specialization_id)` | `CoachSpecialization` |
| `BR-44` | `UNIQUE(subscription_id)` | `BodyMeasurement` |
| `BR-50` | `UNIQUE(trainee_id) WHERE is_current = TRUE` | `WorkoutRoutine` |
| `BR-51` | `UNIQUE(trainee_id, version)` | `WorkoutRoutine` |
| `BR-53` | `CHECK (weekly_rest_days BETWEEN 0 AND 6)` | `WorkoutRoutine` |
| `BR-56` | `CHECK (sets >= 1 AND reps >= 1)` | `Exercise` |
| `BR-57` | `CHECK (target_weight >= 0)` | `Exercise` |
| `BR-58` | `UNIQUE(routine_id, order)` | `WorkoutDay` |
| `BR-58` | `UNIQUE(workout_day_id, order)` | `Exercise` |
| `BR-63` | `UNIQUE(trainee_id, exercise_id, performed_on)` | `ExerciseLog` |
| `BR-71` | `CHECK (start_time < end_time)` | `AccessHour` |

> Capacity rules (`BR-34`, `BR-35`), timing rules (`BR-39` → `BR-42`), and slot overlap (`BR-72`) are not expressed as database constraints. They are applied in application logic inside atomic transactions with row locking (`SELECT … FOR UPDATE`).

### 7.5 Design Decisions

| Decision | Rationale |
|---|---|
| Computed values are not stored: `age` · `subscription_status` · `trainees_count` · `available_slots` · `max_capacity` · `coach_hold_until` | They are derived from dates and relationships on request, so they never conflict with the source data. |
| Renewal creates a new `Subscription` record and does not modify the previous one | Preserves the historical record and feeds the renewal rate (BR-22, BR-79). |
| Routine versions via `is_current` + `version` | Each performance record stays linked to the exercise that was actually performed (BR-59). |
| Deactivation via `is_active` instead of deletion | Protects references and historical records (BR-07). |
| The `token_version` field in `User` | Embedded in JWT tokens; incrementing it invalidates all existing tokens at once (BR-13). |
| Measurements are linked to the subscription, not the trainee | One set per month forms a timeline of progress (BR-43, BR-44). |

### 7.6 Entity Relationship Diagram

```mermaid
erDiagram
    User ||--o| TraineeProfile : ""
    User ||--o| CoachProfile : ""
    CoachProfile |o--o{ TraineeProfile : ""
    CoachProfile ||--o{ CoachSpecialization : ""
    Specialization ||--o{ CoachSpecialization : ""
    TraineeProfile ||--o{ Subscription : ""
    Subscription ||--o| BodyMeasurement : ""
    TraineeProfile ||--o{ WorkoutRoutine : ""
    CoachProfile ||--o{ WorkoutRoutine : ""
    WorkoutRoutine ||--o{ WorkoutDay : ""
    WorkoutDay ||--o{ Exercise : ""
    Exercise ||--o{ ExerciseLog : ""
    TraineeProfile ||--o{ ExerciseLog : ""
    AccessHour
```

Crow's Foot notation. `TraineeProfile` is the center of the model: subscriptions, routines, and performance logs are linked to it, and it is linked to the coach through an optional assignment (0..1). Audit FKs to `User` (`created_by`, `updated_by`) are omitted for clarity. Entity fields are listed in [7.1](#71-database-entities).

---

## 8. State Transitions

> Subscription and assignment states are derived from dates and relationships and are not stored as separate fields.

### 8.1 Account (`User.is_active`)

```mermaid
stateDiagram-v2
    ACTIVE --> INACTIVE : deactivate
    INACTIVE --> ACTIVE : activate
```

Temporary lock: 5 failed logins → 15 min (`locked_until`), independent of `is_active`.

### 8.2 Subscription (derived from dates)

```mermaid
stateDiagram-v2
    state "New record" as NewRecord
    [*] --> ACTIVE
    ACTIVE --> EXPIRED : end_date passes
    ACTIVE --> CANCELLED : staff cancels
    EXPIRED --> NewRecord : renew
    CANCELLED --> NewRecord : new subscription
```

### 8.3 Coach Assignment (derived, not stored)

```mermaid
stateDiagram-v2
    state "GRACE PERIOD" as GRACE
    UNASSIGNED --> ASSIGNED : assign (staff)
    ASSIGNED --> UNASSIGNED : cancel · deactivate
    ASSIGNED --> GRACE : subscription expires
    GRACE --> ASSIGNED : renewed within 3 days
    GRACE --> UNASSIGNED : start of day 4 · System Clock
```

Grace period: the seat is held for 3 days and counted toward the coach capacity of 10.

### 8.4 Workout Routine (`version` + `is_current`)

```mermaid
stateDiagram-v2
    [*] --> CURRENT
    CURRENT --> HISTORICAL : coach edits → new version
```

---

## 9. Permissions Matrix

| Permission | Owner | Staff | Coach | Trainee |
|---|:---:|:---:|:---:|:---:|
| Login / Logout | ✅ | ✅ | ✅ | ✅ |
| Change Password | ✅ | ✅ | ✅ | ✅ |
| Manage Staff | ✅ | ❌ | ❌ | ❌ |
| Manage Coaches | ❌ | ✅ | ❌ | ❌ |
| Manage Trainees | ❌ | ✅ | ❌ | ❌ |
| Reset Password | Staff | Coach · Trainee | ❌ | ❌ |
| Manage Subscriptions | ❌ | ✅ | ❌ | ❌ |
| View Subscription | ❌ | ✅ | ❌ | Own |
| Assign Coach | ❌ | ✅ | ❌ | ❌ |
| View Coach | ✅ | ✅ | Own | Own |
| Record Measurements | ❌ | ✅ | ❌ | ❌ |
| View Measurements | ❌ | ✅ | Assigned | Own |
| Manage Workout Routine | ❌ | ❌ | Assigned | ❌ |
| View Workout Routine | ❌ | ❌ | Assigned | Own |
| Record Performance | ❌ | ❌ | ❌ | Own |
| View Performance | ❌ | ❌ | Assigned | Own |
| Manage Access Hours | ✅ | ✅ | ❌ | ❌ |
| View Access Hours | ✅ | ✅ | ✅ | Own Gender |
| View Statistics | ✅ | ❌ | ❌ | ❌ |

---

## 10. API Endpoints (40)

All paths are prefixed with `/api/v1/`. All endpoints except `AUTH-01` and `AUTH-05` require `Authorization: Bearer <access>`.

### 10.1 Authentication (5 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [AUTH-01](#auth-01--login) | `POST` | `/auth/login/` | Public | FR-AUTH-01, FR-AUTH-06 | 200 |
| [AUTH-02](#auth-02--current-user) | `GET` | `/auth/me/` | Owner, Staff, Coach, Trainee | FR-AUTH-01 | 200 |
| [AUTH-03](#auth-03--change-password) | `POST` | `/auth/change-password/` | Owner, Staff, Coach, Trainee | FR-AUTH-03, FR-AUTH-06 | 200 |
| [AUTH-04](#auth-04--logout) | `POST` | `/auth/logout/` | Owner, Staff, Coach, Trainee | FR-AUTH-02 | 200 |
| [AUTH-05](#auth-05--refresh-token) | `POST` | `/auth/token/refresh/` | Public | FR-AUTH-01 | 200 |

### 10.2 Account Management (7 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [ACC-01](#acc-01--create-account) | `POST` | `/accounts/` | Owner, Staff | FR-ACC-01, FR-ACC-06, FR-ACC-07, FR-ACC-12 | 201 |
| [ACC-02](#acc-02--list-accounts) | `GET` | `/accounts/` | Owner, Staff | FR-ACC-03, FR-ACC-09 | 200 |
| [ACC-03](#acc-03--retrieve-account) | `GET` | `/accounts/{id}/` | Owner, Staff | FR-ACC-03, FR-ACC-09 | 200 |
| [ACC-04](#acc-04--update-account) | `PATCH` | `/accounts/{id}/` | Owner, Staff | FR-ACC-02, FR-ACC-08, FR-ACC-12 | 200 |
| [ACC-05](#acc-05--deactivate-account) | `POST` | `/accounts/{id}/deactivate/` | Owner, Staff | FR-ACC-04, FR-ACC-10 | 200 |
| [ACC-06](#acc-06--activate-account) | `POST` | `/accounts/{id}/activate/` | Owner, Staff | FR-ACC-05, FR-ACC-11 | 200 |
| [ACC-07](#acc-07--reset-password) | `POST` | `/accounts/{id}/reset-password/` | Owner, Staff | FR-AUTH-04, FR-AUTH-05 | 200 |

### 10.3 Specializations (1 API)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [SPC-01](#spc-01--list-specializations) | `GET` | `/specializations/` | Staff | FR-ACC-12 | 200 |

### 10.4 Subscription Management (5 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [SUB-01](#sub-01--create-subscription) | `POST` | `/subscriptions/` | Staff | FR-SUB-01 | 201 |
| [SUB-02](#sub-02--renew-subscription) | `POST` | `/subscriptions/{id}/renew/` | Staff | FR-SUB-02 | 201 |
| [SUB-03](#sub-03--cancel-subscription) | `POST` | `/subscriptions/{id}/cancel/` | Staff | FR-SUB-03 | 200 |
| [SUB-04](#sub-04--list-trainee-subscriptions) | `GET` | `/trainees/{id}/subscriptions/` | Staff, Trainee | FR-SUB-04, FR-SUB-05, FR-SUB-06, FR-SUB-07 | 200 |
| [SUB-05](#sub-05--retrieve-subscription) | `GET` | `/subscriptions/{id}/` | Staff, Trainee | FR-SUB-04, FR-SUB-06 | 200 |

### 10.5 Coach Assignment (5 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [TRN-01](#trn-01--coach-availability) | `GET` | `/coaches/availability/` | Staff | FR-TRN-03 | 200 |
| [TRN-02](#trn-02--assign-or-change-coach) | `PUT` | `/trainees/{id}/coach/` | Staff | FR-TRN-01, FR-TRN-02 | 200 |
| [TRN-03](#trn-03--my-assigned-trainees) | `GET` | `/me/trainees/` | Coach | FR-TRN-04 | 200 |
| [TRN-04](#trn-04--assigned-trainee-details) | `GET` | `/me/trainees/{id}/` | Coach | FR-TRN-05 | 200 |
| [TRN-05](#trn-05--my-coach) | `GET` | `/me/coach/` | Trainee | FR-TRN-06 | 200 |

### 10.6 Body Measurements (3 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [MSR-01](#msr-01--create-body-measurement) | `POST` | `/measurements/` | Staff | FR-MSR-01 | 201 |
| [MSR-02](#msr-02--update-body-measurement) | `PATCH` | `/measurements/{id}/` | Staff | FR-MSR-02 | 200 |
| [MSR-03](#msr-03--measurement-history) | `GET` | `/trainees/{id}/measurements/` | Staff, Coach, Trainee | FR-MSR-03, FR-MSR-04, FR-MSR-05 | 200 |

### 10.7 Workout Routine Management (5 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [RTN-01](#rtn-01--create-workout-routine) | `POST` | `/trainees/{id}/routines/` | Coach | FR-RTN-01, FR-RTN-03, FR-RTN-04, FR-RTN-05, FR-RTN-06, FR-RTN-07 | 201 |
| [RTN-02](#rtn-02--update-workout-routine-new-version) | `PATCH` | `/routines/{id}/` | Coach | FR-RTN-02, FR-RTN-03, FR-RTN-04, FR-RTN-05, FR-RTN-06, FR-RTN-07 | 201 |
| [RTN-03](#rtn-03--current-workout-routine) | `GET` | `/trainees/{id}/routines/current/` | Coach, Trainee | FR-RTN-08, FR-RTN-10 | 200 |
| [RTN-04](#rtn-04--workout-routine-history) | `GET` | `/trainees/{id}/routines/` | Coach, Trainee | FR-RTN-09, FR-RTN-11 | 200 |
| [RTN-05](#rtn-05--retrieve-workout-routine) | `GET` | `/routines/{id}/` | Coach, Trainee | FR-RTN-08, FR-RTN-09, FR-RTN-10, FR-RTN-11 | 200 |

### 10.8 Performance Tracking (3 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [PRF-01](#prf-01--record-exercise-performance) | `POST` | `/exercise-logs/` | Trainee | FR-PRF-01 | 201 |
| [PRF-02](#prf-02--update-exercise-performance) | `PATCH` | `/exercise-logs/{id}/` | Trainee | FR-PRF-02 | 200 |
| [PRF-03](#prf-03--performance-history) | `GET` | `/trainees/{id}/exercise-logs/` | Coach, Trainee | FR-PRF-03, FR-PRF-04 | 200 |

### 10.9 Access Hours Management (3 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [SCH-01](#sch-01--create-access-hour) | `POST` | `/access-hours/` | Owner, Staff | FR-SCH-01 | 201 |
| [SCH-02](#sch-02--update-access-hour) | `PATCH` | `/access-hours/{id}/` | Owner, Staff | FR-SCH-02, FR-SCH-03 | 200 |
| [SCH-03](#sch-03--list-access-hours) | `GET` | `/access-hours/` | Owner, Staff, Coach, Trainee | FR-SCH-04, FR-SCH-05 | 200 |

### 10.10 Administrative Statistics (3 APIs)

| ID | Method | Endpoint | Allowed Roles | Related FR | Success |
|---|---|---|---|---|:---:|
| [STAT-01](#stat-01--subscription-statistics) | `GET` | `/statistics/subscriptions/` | Owner | FR-STAT-01, FR-STAT-06 | 200 |
| [STAT-02](#stat-02--renewal-statistics) | `GET` | `/statistics/renewals/` | Owner | FR-STAT-02 | 200 |
| [STAT-03](#stat-03--coach-statistics) | `GET` | `/statistics/coaches/` | Owner | FR-STAT-03, FR-STAT-04, FR-STAT-05 | 200 |

---

## 11. API Contracts and Constraints

## 11.1 Authentication

---

### AUTH-01 · Login

`POST /api/v1/auth/login/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ✅ Public | ✅ Public | ✅ Public | ✅ Public |

**FR:** FR-AUTH-01, FR-AUTH-06 · **BR:** BR-10, BR-12, BR-14, BR-15

**Request**

```json
{
    "phone": "0912345678",
    "password": "Example@123"
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تسجيل الدخول بنجاح.",
    "data": {
        "access": "<jwt_access_token>",
        "refresh": "<jwt_refresh_token>",
        "token_type": "Bearer",
        "expires_in": 1800,
        "user": {
            "id": 15,
            "first_name": "أحمد",
            "last_name": "محمد",
            "role": "TRAINEE",
            "must_change_password": false
        }
    },
    "errors": null
}
```

**Constraints**

- Phone number and password are mandatory.
- The account must be active.
- The account is locked for 15 minutes after five consecutive failed attempts.
- When `must_change_password = true`, only `AUTH-02`, `AUTH-03`, and `AUTH-04` are allowed.
- Tokens are sent afterwards in the header `Authorization: Bearer <access>`.
- The password or any sensitive data is never returned.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 401 | `invalid_credentials` | Incorrect phone number or password. | رقم الهاتف أو كلمة المرور غير صحيحة. |
| 429 | `account_locked` | Account temporarily locked, try again after 15 minutes. | الحساب مقفل مؤقتًا، حاول بعد 15 دقيقة. |

---

### AUTH-02 · Current User

`GET /api/v1/auth/me/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Own | Own | Own | Own |

**FR:** FR-AUTH-01

**Request**

```http
GET /api/v1/auth/me/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع بيانات المستخدم بنجاح.",
    "data": {
        "id": 15,
        "first_name": "أحمد",
        "last_name": "محمد",
        "phone": "0912345678",
        "gender": "MALE",
        "role": "TRAINEE",
        "is_active": true,
        "must_change_password": false
    },
    "errors": null
}
```

**Constraints**

- The user is identified from the Access Token.
- No `user_id` is accepted from the client.
- Another user's data cannot be viewed.

**Errors:** Common errors only.

---

### AUTH-03 · Change Password

`POST /api/v1/auth/change-password/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Own | Own | Own | Own |

**FR:** FR-AUTH-03, FR-AUTH-06 · **BR:** BR-10, BR-11, BR-13

**Request**

```json
{
    "current_password": "Example@123",
    "new_password": "NewExample@456",
    "confirm_password": "NewExample@456"
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تغيير كلمة المرور بنجاح.",
    "data": null,
    "errors": null
}
```

**Constraints**

- The current password is mandatory.
- The new password is at least 8 characters and matches the confirmation field.
- It must differ from the current password.
- `must_change_password` becomes `false` on success.
- The user's other Refresh tokens are invalidated.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `incorrect_current_password` | The current password is incorrect. | كلمة المرور الحالية غير صحيحة. |
| 400 | `password_mismatch` | The passwords do not match. | كلمتا المرور غير متطابقتين. |
| 400 | `weak_password` | The password is weak. | كلمة المرور ضعيفة. |
| 400 | `same_password` | The new password is identical to the current one. | كلمة المرور الجديدة مطابقة للحالية. |

---

### AUTH-04 · Logout

`POST /api/v1/auth/logout/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Own | Own | Own | Own |

**FR:** FR-AUTH-02 · **BR:** BR-15

**Request**

```json
{
    "refresh": "<jwt_refresh_token>"
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تسجيل الخروج بنجاح.",
    "data": null,
    "errors": null
}
```

**Constraints**

- The submitted Refresh Token is added to the blacklist.
- Logins from other devices are not affected.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 401 | `token_invalid` | The token is invalid or expired. | الرمز غير صالح أو منتهي الصلاحية. |

---

### AUTH-05 · Refresh Token

`POST /api/v1/auth/token/refresh/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ✅ Public | ✅ Public | ✅ Public | ✅ Public |

**FR:** FR-AUTH-01 · **BR:** BR-13, BR-14

**Request**

```json
{
    "refresh": "<jwt_refresh_token>"
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تجديد رمز الدخول بنجاح.",
    "data": {"access": "<jwt_access_token>", "expires_in": 1800},
    "errors": null
}
```

**Constraints**

- The Refresh Token must be valid and not in the blacklist.
- The token is rejected if it does not match the user's current `token_version`.
- Refresh is rejected if the account is deactivated.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 401 | `token_invalid` | The token is invalid or expired. | الرمز غير صالح أو منتهي الصلاحية. |

---

## 11.2 Account Management

---

### ACC-01 · Create Account

`POST /api/v1/accounts/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Staff | Coach · Trainee | ❌ | ❌ |

**FR:** FR-ACC-01, FR-ACC-06, FR-ACC-07, FR-ACC-12 · **BR:** BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-10

**Request — Staff**

```json
{
    "first_name": "محمد",
    "last_name": "أحمد",
    "phone": "0912345678",
    "gender": "MALE",
    "role": "STAFF"
}
```

**Request — Trainee**

```json
{
    "first_name": "أحمد",
    "last_name": "محمد",
    "phone": "0945678901",
    "gender": "MALE",
    "role": "TRAINEE",
    "profile": {"birth_date": "2002-05-15"}
}
```

**Request — Coach**

```json
{
    "first_name": "خالد",
    "last_name": "علي",
    "phone": "0934567890",
    "gender": "MALE",
    "role": "COACH",
    "profile": {
        "years_of_experience": 5,
        "specializations": [1, 3],
        "bio": "مدرب متخصص في بناء العضلات."
    }
}
```

**Response — 201 Created**

```json
{
    "status_code": 201,
    "message": "تم إنشاء الحساب بنجاح.",
    "data": {
        "id": 15,
        "first_name": "أحمد",
        "last_name": "محمد",
        "phone": "0945678901",
        "role": "TRAINEE",
        "is_active": true,
        "temporary_password": "<generated_password>"
    },
    "errors": null
}
```

**Constraints**

- The owner creates Staff accounts only, and staff create Coach and Trainee accounts only.
- The phone number is unique.
- An Owner account cannot be created.
- The account and its related profile are created in one transaction.
- A temporary password is generated and shown only once.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_role` | Invalid account type. | نوع الحساب غير صالح. |
| 400 | `invalid_specialization` | Invalid specialization. | التخصص غير صالح. |
| 409 | `phone_already_exists` | The phone number is already in use. | رقم الهاتف مستخدم مسبقًا. |

---

### ACC-02 · List Accounts

`GET /api/v1/accounts/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Staff | Coach · Trainee | ❌ | ❌ |

**FR:** FR-ACC-03, FR-ACC-09

**Query parameters:** `search`, `role`, `gender`, `is_active`, `ordering`, `page`, `page_size`

**Request**

```http
GET /api/v1/accounts/?role=TRAINEE&page=1&page_size=20
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع الحسابات بنجاح.",
    "data": {
        "count": 1,
        "total_pages": 1,
        "current_page": 1,
        "page_size": 20,
        "next": null,
        "previous": null,
        "results": [
            {
                "id": 15,
                "first_name": "أحمد",
                "last_name": "محمد",
                "phone": "0945678901",
                "gender": "MALE",
                "role": "TRAINEE",
                "is_active": true
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- The owner sees Staff accounts only, and staff see Coach and Trainee accounts only.
- Permissions are applied before search, filtering, and pagination.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `invalid_page` | The requested page does not exist. | الصفحة المطلوبة غير موجودة. |

---

### ACC-03 · Retrieve Account

`GET /api/v1/accounts/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Staff | Coach · Trainee | ❌ | ❌ |

**FR:** FR-ACC-03, FR-ACC-09

**Request**

```http
GET /api/v1/accounts/15/
```

**Response — 200 OK (Trainee)**

```json
{
    "status_code": 200,
    "message": "تم استرجاع بيانات الحساب بنجاح.",
    "data": {
        "id": 15,
        "first_name": "أحمد",
        "last_name": "محمد",
        "phone": "0945678901",
        "gender": "MALE",
        "role": "TRAINEE",
        "is_active": true,
        "profile": {
            "birth_date": "2002-05-15",
            "age": 24,
            "assigned_coach": {"id": 7, "full_name": "خالد علي"}
        }
    },
    "errors": null
}
```

**`profile` — Coach**

```json
{
    "years_of_experience": 5,
    "bio": "مدرب متخصص في بناء العضلات.",
    "photo": "/media/coaches/7.jpg",
    "specializations": [{"id": 1, "name": "كمال الأجسام"}],
    "trainees_count": 8,
    "available_slots": 2
}
```

**Constraints**

- An account outside the permission scope cannot be viewed.
- `profile` changes according to the account type, and is `null` for Staff.
- `age`, `trainees_count`, and `available_slots` are computed and not stored.
- Passwords or token data are never returned.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `account_not_found` | The requested account does not exist. | الحساب المطلوب غير موجود. |

---

### ACC-04 · Update Account

`PATCH /api/v1/accounts/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Staff | Coach · Trainee | ❌ | ❌ |

**FR:** FR-ACC-02, FR-ACC-08, FR-ACC-12 · **BR:** BR-01, BR-02, BR-06, BR-33

**Request**

```json
{
    "last_name": "الأحمد",
    "phone": "0933333333"
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تحديث بيانات الحساب بنجاح.",
    "data": {
        "id": 15,
        "first_name": "أحمد",
        "last_name": "الأحمد",
        "phone": "0933333333",
        "role": "TRAINEE",
        "is_active": true
    },
    "errors": null
}
```

**Constraints**

- `id`, `role`, `password`, `is_active`, and `assigned_coach` cannot be edited.
- Gender compatibility with the current assignment is preserved.
- Staff edit coach specializations and the professional profile.
- Supports `multipart/form-data` when uploading a coach photo, and `JSON` for text data.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `account_not_found` | The requested account does not exist. | الحساب المطلوب غير موجود. |
| 409 | `phone_already_exists` | The phone number is already in use. | رقم الهاتف مستخدم مسبقًا. |
| 409 | `gender_mismatch` | The gender conflicts with the current assignment. | يتعارض الجنس مع الإسناد الحالي. |

---

### ACC-05 · Deactivate Account

`POST /api/v1/accounts/{id}/deactivate/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Staff | Coach · Trainee | ❌ | ❌ |

**FR:** FR-ACC-04, FR-ACC-10 · **BR:** BR-07, BR-08, BR-09, BR-13

**Request:** No body.

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تعطيل الحساب بنجاح.",
    "data": {"id": 15, "is_active": false},
    "errors": null
}
```

**Constraints**

- Deactivating a coach who has assigned trainees is prevented.
- Deactivating a trainee removes their coach assignment.
- All tokens of the deactivated account are invalidated.
- Previous records are kept.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `account_not_found` | The requested account does not exist. | الحساب المطلوب غير موجود. |
| 409 | `account_already_inactive` | The account is already deactivated. | الحساب معطّل مسبقًا. |
| 409 | `coach_has_assigned_trainees` | Trainees must be redistributed before deactivating the coach. | يجب إعادة توزيع المشتركين قبل تعطيل المدرب. |

---

### ACC-06 · Activate Account

`POST /api/v1/accounts/{id}/activate/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Staff | Coach · Trainee | ❌ | ❌ |

**FR:** FR-ACC-05, FR-ACC-11 · **BR:** BR-09

**Request:** No body.

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تفعيل الحساب بنجاح.",
    "data": {"id": 15, "is_active": true},
    "errors": null
}
```

**Constraints**

- The account must be deactivated.
- The trainee does not get their previous coach back automatically.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `account_not_found` | The requested account does not exist. | الحساب المطلوب غير موجود. |
| 409 | `account_already_active` | The account is already active. | الحساب مفعّل مسبقًا. |

---

### ACC-07 · Reset Password

`POST /api/v1/accounts/{id}/reset-password/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| Staff | Coach · Trainee | ❌ | ❌ |

**FR:** FR-AUTH-04, FR-AUTH-05 · **BR:** BR-10, BR-13

**Request:** No body.

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تمت إعادة تعيين كلمة المرور بنجاح.",
    "data": {
        "id": 15,
        "temporary_password": "<generated_password>",
        "must_change_password": true
    },
    "errors": null
}
```

**Constraints**

- The owner for Staff accounts, and staff for Coach and Trainee accounts.
- A new temporary password is generated.
- All previous tokens are invalidated by incrementing `token_version`.
- `must_change_password` becomes `true`.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `account_not_found` | The requested account does not exist. | الحساب المطلوب غير موجود. |

---

## 11.3 Specializations

---

### SPC-01 · List Specializations

`GET /api/v1/specializations/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | ❌ |

**FR:** FR-ACC-12 · **BR:** BR-06

**Request**

```http
GET /api/v1/specializations/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع التخصصات بنجاح.",
    "data": [
        {"id": 1, "name": "كمال الأجسام"},
        {"id": 2, "name": "اللياقة البدنية"},
        {"id": 3, "name": "تدريب القوة"}
    ],
    "errors": null
}
```

**Constraints**

- Returns active specializations only, without pagination.
- Used when creating a coach account or editing their profile.
- The list is initialized as part of the system's seed data.

**Errors:** Common errors only.

---

## 11.4 Subscription Management

---

### SUB-01 · Create Subscription

`POST /api/v1/subscriptions/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | ❌ |

**FR:** FR-SUB-01 · **BR:** BR-16, BR-17, BR-18, BR-19, BR-20, BR-21

**Request**

```json
{
    "trainee_id": 15
}
```

**Response — 201 Created**

```json
{
    "status_code": 201,
    "message": "تم إنشاء الاشتراك بنجاح.",
    "data": {
        "id": 101,
        "trainee_id": 15,
        "start_date": "2026-12-12",
        "end_date": "2027-01-11",
        "status": "ACTIVE"
    },
    "errors": null
}
```

**Constraints**

- The trainee account must be active, with no other active subscription.
- The subscription starts on today's date and its end is calculated automatically.
- Payment is outside the system; no price, payment status, or dates are accepted from the client.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `trainee_not_found` | The trainee does not exist. | المشترك غير موجود. |
| 409 | `inactive_trainee` | The trainee account is not active. | حساب المشترك غير فعال. |
| 409 | `active_subscription_exists` | The trainee has an active subscription. | يمتلك المشترك اشتراكًا فعالًا. |

---

### SUB-02 · Renew Subscription

`POST /api/v1/subscriptions/{id}/renew/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | ❌ |

**FR:** FR-SUB-02 · **BR:** BR-17, BR-18, BR-20, BR-21, BR-22, BR-39, BR-42

**Request** (no body)

```http
POST /api/v1/subscriptions/101/renew/
```

**Response — 201 Created**

```json
{
    "status_code": 201,
    "message": "تم تجديد الاشتراك بنجاح.",
    "data": {
        "id": 102,
        "trainee_id": 15,
        "start_date": "2027-01-12",
        "end_date": "2027-02-11",
        "status": "ACTIVE",
        "coach_retained": true
    },
    "errors": null
}
```

**Constraints**

- The subscription must be expired and be the trainee's latest subscription.
- Renewal creates a new record, and early renewal is prevented.
- The coach is retained if renewal happens within the three-day grace period.
- `coach_retained` is computed.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `subscription_not_found` | The subscription does not exist. | الاشتراك غير موجود. |
| 409 | `subscription_not_expired` | The current subscription has not expired yet. | لم تنتهِ صلاحية الاشتراك الحالي. |
| 409 | `subscription_cancelled` | A cancelled subscription cannot be renewed. | لا يمكن تجديد اشتراك ملغى. |
| 409 | `subscription_not_latest` | The trainee's latest subscription must be selected. | يجب اختيار آخر اشتراك للمشترك. |
| 409 | `active_subscription_exists` | An active subscription already exists. | يوجد اشتراك فعال مسبقًا. |
| 409 | `inactive_trainee` | The trainee account is not active. | حساب المشترك غير فعال. |

---

### SUB-03 · Cancel Subscription

`POST /api/v1/subscriptions/{id}/cancel/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | ❌ |

**FR:** FR-SUB-03 · **BR:** BR-25, BR-26, BR-27, BR-28

**Request**

```json
{
    "cancellation_reason": "إلغاء الاشتراك بناءً على طلب المشترك."
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم إلغاء الاشتراك بنجاح.",
    "data": {
        "id": 101,
        "status": "CANCELLED",
        "cancelled_at": "2026-12-20T10:30:00Z",
        "cancelled_by": 3,
        "cancellation_reason": "إلغاء الاشتراك بناءً على طلب المشترك."
    },
    "errors": null
}
```

**Constraints**

- For active subscriptions only, and the cancellation reason is mandatory.
- The responsible staff member is identified from the Token.
- The coach assignment is removed within the same transaction.
- The cancellation cannot be reverted.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `cancellation_reason_required` | A cancellation reason is required. | سبب الإلغاء مطلوب. |
| 404 | `subscription_not_found` | The subscription does not exist. | الاشتراك غير موجود. |
| 409 | `subscription_already_cancelled` | The subscription is already cancelled. | الاشتراك ملغى مسبقًا. |
| 409 | `subscription_expired` | An expired subscription cannot be cancelled. | لا يمكن إلغاء اشتراك منتهٍ. |

---

### SUB-04 · List Trainee Subscriptions

`GET /api/v1/trainees/{id}/subscriptions/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | Own |

**FR:** FR-SUB-04, FR-SUB-05, FR-SUB-06, FR-SUB-07 · **BR:** BR-23, BR-29

**Query parameters:** `status`, `start_date_from`, `start_date_to`, `ordering`, `page`, `page_size`

**Request**

```http
GET /api/v1/trainees/15/subscriptions/?status=ACTIVE
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع الاشتراكات بنجاح.",
    "data": {
        "count": 1,
        "total_pages": 1,
        "current_page": 1,
        "page_size": 20,
        "next": null,
        "previous": null,
        "results": [
            {
                "id": 101,
                "start_date": "2026-12-12",
                "end_date": "2027-01-11",
                "status": "ACTIVE"
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- The trainee sees only their own subscriptions.
- Default ordering is from newest to oldest.
- The status is calculated automatically.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_status` | Invalid subscription status. | حالة الاشتراك غير صالحة. |
| 400 | `invalid_date_range` | Invalid time period. | الفترة الزمنية غير صالحة. |
| 404 | `trainee_not_found` | The trainee does not exist. | المشترك غير موجود. |

---

### SUB-05 · Retrieve Subscription

`GET /api/v1/subscriptions/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | Own |

**FR:** FR-SUB-04, FR-SUB-06 · **BR:** BR-23, BR-29

**Request**

```http
GET /api/v1/subscriptions/101/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع بيانات الاشتراك بنجاح.",
    "data": {
        "id": 101,
        "trainee_id": 15,
        "start_date": "2026-12-12",
        "end_date": "2027-01-11",
        "status": "ACTIVE",
        "cancelled_at": null,
        "cancellation_reason": null,
        "has_measurements": true
    },
    "errors": null
}
```

**Constraints**

- The trainee sees only their own subscriptions.
- Internal administrative data is not shown to the trainee.
- `has_measurements` is computed.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `subscription_not_found` | The subscription does not exist. | الاشتراك غير موجود. |

---

## 11.5 Coach Assignment

---

### TRN-01 · Coach Availability

`GET /api/v1/coaches/availability/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | ❌ |

**FR:** FR-TRN-03 · **BR:** BR-32, BR-34, BR-40

**Query parameters:** `gender`, `specialization_id`, `is_available`, `search`, `page`, `page_size`

**Request**

```http
GET /api/v1/coaches/availability/?gender=MALE&is_available=true
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع المدربين بنجاح.",
    "data": {
        "count": 1,
        "total_pages": 1,
        "current_page": 1,
        "page_size": 20,
        "next": null,
        "previous": null,
        "results": [
            {
                "id": 7,
                "full_name": "خالد علي",
                "gender": "MALE",
                "years_of_experience": 5,
                "max_capacity": 10,
                "trainees_count": 8,
                "available_slots": 2,
                "is_available": true
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- Returns active coaches only.
- Reserved capacity includes trainees within the renewal grace period.
- `trainees_count` and `available_slots` are computed.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_filter` | Invalid filter value. | قيمة التصفية غير صالحة. |

---

### TRN-02 · Assign or Change Coach

`PUT /api/v1/trainees/{id}/coach/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | ❌ |

**FR:** FR-TRN-01, FR-TRN-02 · **BR:** BR-30, BR-32, BR-33, BR-34, BR-35, BR-36, BR-37

**Request**

```json
{
    "coach_id": 7
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم إسناد المدرب بنجاح.",
    "data": {
        "trainee_id": 15,
        "assigned_coach": {"id": 7, "full_name": "خالد علي"},
        "available_slots": 1
    },
    "errors": null
}
```

**Error Example — 409**

```json
{
    "status_code": 409,
    "message": "بلغ المدرب الحد الأقصى للمشتركين.",
    "data": null,
    "errors": {
        "code": "coach_capacity_exceeded",
        "fields": {},
        "details": {"max_capacity": 10, "current_trainees": 10}
    }
}
```

**Constraints**

- At most one coach per trainee.
- The coach and trainee must both be active and of matching gender.
- The new coach must have a free seat, and the previous seat is released.
- Re-assigning the same coach does not change the count.
- Executed within an atomic transaction with row locking.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `trainee_not_found` | The trainee does not exist. | المشترك غير موجود. |
| 404 | `coach_not_found` | The coach does not exist. | المدرب غير موجود. |
| 409 | `inactive_coach` | The coach is not active. | المدرب غير فعال. |
| 409 | `inactive_trainee` | The trainee is not active. | المشترك غير فعال. |
| 409 | `gender_mismatch` | The coach's gender is not compatible with the trainee's gender. | جنس المدرب لا يتوافق مع جنس المشترك. |
| 409 | `coach_capacity_exceeded` | The coach has reached the maximum number of trainees. | بلغ المدرب الحد الأقصى للمشتركين. |

---

### TRN-03 · My Assigned Trainees

`GET /api/v1/me/trainees/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | ✅ | ❌ |

**FR:** FR-TRN-04 · **BR:** BR-36, BR-38

**Request**

```http
GET /api/v1/me/trainees/?page=1
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع المشتركين بنجاح.",
    "data": {
        "count": 1,
        "total_pages": 1,
        "current_page": 1,
        "page_size": 20,
        "next": null,
        "previous": null,
        "results": [
            {
                "id": 15,
                "full_name": "أحمد محمد",
                "age": 24,
                "gender": "MALE",
                "has_current_routine": true
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- The coach is identified from the Token.
- Only active accounts assigned to them are shown.
- Phone numbers or contact data are not returned.

**Errors:** Common errors only.

---

### TRN-04 · Assigned Trainee Details

`GET /api/v1/me/trainees/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | Assigned | ❌ |

**FR:** FR-TRN-05 · **BR:** BR-36, BR-37, BR-38

**Request**

```http
GET /api/v1/me/trainees/15/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع بيانات المشترك بنجاح.",
    "data": {
        "id": 15,
        "first_name": "أحمد",
        "last_name": "محمد",
        "age": 24,
        "gender": "MALE",
        "current_routine_id": 12,
        "has_measurements": true
    },
    "errors": null
}
```

**Constraints**

- The trainee must be assigned to the current coach.
- Contact data and administrative subscription information are not shown.
- The previous coach loses access as soon as the assignment changes.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `trainee_not_found` | The trainee does not exist or is not available. | المشترك غير موجود أو غير متاح. |

---

### TRN-05 · My Coach

`GET /api/v1/me/coach/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | ❌ | Own |

**FR:** FR-TRN-06 · **BR:** BR-30, BR-31

**Request**

```http
GET /api/v1/me/coach/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع بيانات المدرب بنجاح.",
    "data": {
        "id": 7,
        "full_name": "خالد علي",
        "photo": "/media/coaches/7.jpg",
        "years_of_experience": 5,
        "bio": "مدرب متخصص في بناء العضلات.",
        "specializations": [{"id": 1, "name": "كمال الأجسام"}]
    },
    "errors": null
}
```

**Constraints**

- The trainee is identified from the Token.
- When there is no coach, `200` is returned with `data = null`.
- Other coaches' data is not shown.

**Errors:** Common errors only.

---

## 11.6 Body Measurements

---

### MSR-01 · Create Body Measurement

`POST /api/v1/measurements/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | ❌ |

**FR:** FR-MSR-01 · **BR:** BR-43, BR-44, BR-45, BR-46

**Request**

```json
{
    "subscription_id": 101,
    "height": "175.00",
    "weight": "78.50",
    "chest": "98.00",
    "waist": "82.00",
    "arm": "34.00",
    "thigh": "55.00",
    "muscle_mass": "35.20",
    "body_fat_percentage": "18.50"
}
```

**Response — 201 Created**

```json
{
    "status_code": 201,
    "message": "تم تسجيل القياسات بنجاح.",
    "data": {
        "id": 31,
        "subscription_id": 101,
        "height": "175.00",
        "weight": "78.50",
        "chest": "98.00",
        "waist": "82.00",
        "arm": "34.00",
        "thigh": "55.00",
        "muscle_mass": "35.20",
        "body_fat_percentage": "18.50",
        "created_at": "2026-12-12T10:30:00Z"
    },
    "errors": null
}
```

**Constraints**

- Height and weight are mandatory, and the other measurements are optional.
- Measurements are positive, and the body fat percentage is between 0 and 100.
- One set of measurements per active subscription.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `subscription_not_found` | The subscription does not exist. | الاشتراك غير موجود. |
| 409 | `inactive_subscription` | The subscription is not active. | الاشتراك غير فعال. |
| 409 | `measurement_already_exists` | Measurements are already recorded for this subscription. | توجد قياسات مسجلة لهذا الاشتراك. |

---

### MSR-02 · Update Body Measurement

`PATCH /api/v1/measurements/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | ❌ | ❌ |

**FR:** FR-MSR-02 · **BR:** BR-43, BR-46, BR-47

**Request**

```json
{
    "weight": "79.00",
    "waist": "83.00"
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تصحيح القياسات بنجاح.",
    "data": {
        "id": 31,
        "subscription_id": 101,
        "weight": "79.00",
        "waist": "83.00",
        "updated_at": "2026-12-14T11:00:00Z"
    },
    "errors": null
}
```

**Constraints**

- Correction is allowed only while the linked subscription is valid.
- The subscription linked to the record cannot be changed.
- Measurements of previous subscriptions are not edited.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `measurement_not_found` | The measurement record does not exist. | سجل القياسات غير موجود. |
| 409 | `measurement_locked` | The period allowed for editing the measurements has ended. | انتهت الفترة المسموح فيها بتعديل القياسات. |

---

### MSR-03 · Measurement History

`GET /api/v1/trainees/{id}/measurements/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ✅ | Assigned | Own |

**FR:** FR-MSR-03, FR-MSR-04, FR-MSR-05 · **BR:** BR-47, BR-48

**Request**

```http
GET /api/v1/trainees/15/measurements/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع سجل القياسات بنجاح.",
    "data": {
        "count": 1,
        "total_pages": 1,
        "current_page": 1,
        "page_size": 20,
        "next": null,
        "previous": null,
        "results": [
            {
                "id": 31,
                "subscription_id": 101,
                "height": "175.00",
                "weight": "79.00",
                "chest": "98.00",
                "waist": "83.00",
                "arm": "34.00",
                "thigh": "55.00",
                "muscle_mass": "35.20",
                "body_fat_percentage": "18.50",
                "created_at": "2026-12-12T10:30:00Z"
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- Ordering is from newest to oldest.
- The trainee sees only their own measurements.
- The coach sees only the measurements of trainees assigned to them.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `trainee_not_found` | The trainee does not exist or is not available. | المشترك غير موجود أو غير متاح. |

---

## 11.7 Workout Routine Management

---

### RTN-01 · Create Workout Routine

`POST /api/v1/trainees/{id}/routines/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | Assigned | ❌ |

**FR:** FR-RTN-01, FR-RTN-03, FR-RTN-04, FR-RTN-05, FR-RTN-06, FR-RTN-07 · **BR:** BR-49, BR-50, BR-52, BR-53, BR-54, BR-55, BR-56, BR-57, BR-58

> The routine, its sessions, and its exercises are managed with a single nested JSON request. There are no separate endpoints for `WorkoutDay` and `Exercise`.

**Request — Nested JSON**

```json
{
    "name": "برنامج بناء العضلات",
    "description": "برنامج تدريبي للمستوى المتوسط.",
    "weekly_rest_days": 2,
    "days": [
        {
            "name": "Push",
            "order": 1,
            "exercises": [
                {
                    "name": "Bench Press",
                    "sets": 4,
                    "reps": 12,
                    "target_weight": "40.00",
                    "rest_seconds": 60,
                    "notes": "الالتزام بالوزن المحدد.",
                    "order": 1
                },
                {
                    "name": "Chest Fly",
                    "sets": 3,
                    "reps": 12,
                    "target_weight": "20.00",
                    "rest_seconds": 45,
                    "order": 2
                }
            ]
        },
        {
            "name": "Pull",
            "order": 2,
            "exercises": [
                {
                    "name": "Lat Pulldown",
                    "sets": 4,
                    "reps": 10,
                    "target_weight": "35.00",
                    "rest_seconds": 60,
                    "order": 1
                }
            ]
        }
    ]
}
```

**Response — 201 Created**

```json
{
    "status_code": 201,
    "message": "تم إنشاء البرنامج التدريبي بنجاح.",
    "data": {
        "id": 12,
        "trainee_id": 15,
        "coach_id": 7,
        "name": "برنامج بناء العضلات",
        "version": 1,
        "weekly_rest_days": 2,
        "is_current": true,
        "days_count": 2,
        "exercises_count": 3
    },
    "errors": null
}
```

**Constraints**

- Only the current coach creates the routine, and is identified from the Token.
- Only one current routine per trainee.
- Rest days are between 0 and 6.
- At least one session, and at least one exercise per session.
- Duplicate ordering of sessions and exercises is prevented.
- All components are saved within a single atomic transaction.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_rest_days` | Invalid number of rest days. | عدد أيام الراحة غير صالح. |
| 400 | `empty_routine` | At least one training session must be added. | يجب إضافة حصة تدريبية واحدة على الأقل. |
| 400 | `empty_workout_day` | At least one exercise must be added. | يجب إضافة تمرين واحد على الأقل. |
| 400 | `duplicate_order` | Duplicate item order. | ترتيب العناصر مكرر. |
| 404 | `trainee_not_found` | The trainee does not exist or is not available. | المشترك غير موجود أو غير متاح. |
| 409 | `current_routine_exists` | A current training routine already exists. | يوجد برنامج تدريبي حالي. |

---

### RTN-02 · Update Workout Routine (New Version)

`PATCH /api/v1/routines/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | Assigned | ❌ |

**FR:** FR-RTN-02, FR-RTN-03, FR-RTN-04, FR-RTN-05, FR-RTN-06, FR-RTN-07 · **BR:** BR-49, BR-50, BR-51, BR-59

**Request**

```json
{
    "name": "برنامج بناء العضلات - المستوى الثاني",
    "weekly_rest_days": 1
}
```

**Response — 201 Created**

```json
{
    "status_code": 201,
    "message": "تم إنشاء إصدار جديد من البرنامج بنجاح.",
    "data": {
        "id": 13,
        "trainee_id": 15,
        "coach_id": 7,
        "name": "برنامج بناء العضلات - المستوى الثاني",
        "version": 2,
        "weekly_rest_days": 1,
        "is_current": true
    },
    "errors": null
}
```

**Constraints**

- Only the current version can be edited, and the edit creates a new version.
- The previous version becomes historical.
- Unmodified fields, sessions, and exercises are copied to the new version.
- Sending `days` replaces the entire session structure in the new version.
- Performance records remain linked to the exercises of the original version.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_routine_structure` | Invalid training routine structure. | بنية البرنامج التدريبي غير صالحة. |
| 404 | `routine_not_found` | The routine does not exist or is not available. | البرنامج غير موجود أو غير متاح. |
| 409 | `historical_routine_locked` | A previous version cannot be edited. | لا يمكن تعديل إصدار سابق. |
| 409 | `routine_version_conflict` | The routine was updated by another operation. | تم تحديث البرنامج بواسطة عملية أخرى. |

---

### RTN-03 · Current Workout Routine

`GET /api/v1/trainees/{id}/routines/current/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | Assigned | Own |

**FR:** FR-RTN-08, FR-RTN-10 · **BR:** BR-49, BR-50, BR-52

**Request**

```http
GET /api/v1/trainees/15/routines/current/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع البرنامج الحالي بنجاح.",
    "data": {
        "id": 13,
        "name": "برنامج بناء العضلات - المستوى الثاني",
        "version": 2,
        "is_current": true,
        "weekly_rest_days": 1,
        "coach": {"id": 7, "full_name": "خالد علي"},
        "days": [
            {
                "id": 21,
                "name": "Push",
                "order": 1,
                "exercises": [
                    {
                        "id": 55,
                        "name": "Bench Press",
                        "sets": 4,
                        "reps": 12,
                        "target_weight": "40.00",
                        "rest_seconds": 60,
                        "notes": "الالتزام بالوزن المحدد.",
                        "order": 1
                    },
                    {
                        "id": 56,
                        "name": "Chest Fly",
                        "sets": 3,
                        "reps": 12,
                        "target_weight": "20.00",
                        "rest_seconds": 45,
                        "notes": null,
                        "order": 2
                    }
                ]
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- Sessions and exercises are returned in order.
- The trainee sees their own routine, and the current coach sees the trainee's routine.
- When there is no current routine, `200` is returned with `data = null`.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `trainee_not_found` | The trainee does not exist or is not available. | المشترك غير موجود أو غير متاح. |

---

### RTN-04 · Workout Routine History

`GET /api/v1/trainees/{id}/routines/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | Assigned | Own |

**FR:** FR-RTN-09, FR-RTN-11 · **BR:** BR-51, BR-59

**Request**

```http
GET /api/v1/trainees/15/routines/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع إصدارات البرنامج بنجاح.",
    "data": {
        "count": 2,
        "total_pages": 1,
        "current_page": 1,
        "page_size": 20,
        "next": null,
        "previous": null,
        "results": [
            {
                "id": 13,
                "name": "برنامج بناء العضلات - المستوى الثاني",
                "version": 2,
                "is_current": true,
                "created_at": "2026-12-20T10:00:00Z"
            },
            {
                "id": 12,
                "name": "برنامج بناء العضلات",
                "version": 1,
                "is_current": false,
                "created_at": "2026-12-12T10:00:00Z"
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- Versions are ordered from newest to oldest.
- Historical versions are read-only.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `trainee_not_found` | The trainee does not exist or is not available. | المشترك غير موجود أو غير متاح. |

---

### RTN-05 · Retrieve Workout Routine

`GET /api/v1/routines/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | Assigned | Own |

**FR:** FR-RTN-08, FR-RTN-09, FR-RTN-10, FR-RTN-11 · **BR:** BR-51, BR-59

**Request**

```http
GET /api/v1/routines/12/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع البرنامج بنجاح.",
    "data": {
        "id": 12,
        "name": "برنامج بناء العضلات",
        "version": 1,
        "is_current": false,
        "weekly_rest_days": 2,
        "coach": {"id": 7, "full_name": "خالد علي"},
        "days": [
            {
                "id": 21,
                "name": "Push",
                "order": 1,
                "exercises": [
                    {
                        "id": 55,
                        "name": "Bench Press",
                        "sets": 4,
                        "reps": 12,
                        "target_weight": "40.00",
                        "rest_seconds": 60,
                        "notes": "الالتزام بالوزن المحدد.",
                        "order": 1
                    },
                    {
                        "id": 56,
                        "name": "Chest Fly",
                        "sets": 3,
                        "reps": 12,
                        "target_weight": "20.00",
                        "rest_seconds": 45,
                        "notes": null,
                        "order": 2
                    }
                ]
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- Viewing current and historical versions is allowed.
- Routine ownership and the current assignment are verified.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `routine_not_found` | The routine does not exist or is not available. | البرنامج غير موجود أو غير متاح. |

---

## 11.8 Performance Tracking

---

### PRF-01 · Record Exercise Performance

`POST /api/v1/exercise-logs/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | ❌ | Own |

**FR:** FR-PRF-01 · **BR:** BR-60, BR-61, BR-62, BR-63, BR-64, BR-68

**Request**

```json
{
    "exercise_id": 55,
    "actual_sets": 4,
    "actual_reps": 10,
    "actual_weight": "37.50"
}
```

**Response — 201 Created**

```json
{
    "status_code": 201,
    "message": "تم تسجيل الأداء بنجاح.",
    "data": {
        "id": 201,
        "exercise_id": 55,
        "exercise_name": "Bench Press",
        "actual_sets": 4,
        "actual_reps": 10,
        "actual_weight": "37.50",
        "performed_on": "2026-12-15"
    },
    "errors": null
}
```

**Constraints**

- Requires an active subscription.
- The exercise must belong to the current routine.
- The trainee is identified from the Token, and the date is set automatically.
- One record for the same exercise per day.
- Sets and reps are positive, and the weight is zero or more.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `exercise_not_found` | The exercise does not exist or is not available. | التمرين غير موجود أو غير متاح. |
| 409 | `inactive_subscription` | Recording performance requires an active subscription. | يتطلب تسجيل الأداء اشتراكًا فعالًا. |
| 409 | `exercise_not_in_current_routine` | The exercise is not part of the current routine. | التمرين غير موجود ضمن البرنامج الحالي. |
| 409 | `exercise_already_logged` | Performance for this exercise has already been recorded today. | تم تسجيل أداء هذا التمرين اليوم. |

---

### PRF-02 · Update Exercise Performance

`PATCH /api/v1/exercise-logs/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | ❌ | Own |

**FR:** FR-PRF-02 · **BR:** BR-65, BR-66

**Request**

```json
{
    "actual_reps": 12,
    "actual_weight": "40.00"
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تعديل سجل الأداء بنجاح.",
    "data": {
        "id": 201,
        "exercise_id": 55,
        "actual_sets": 4,
        "actual_reps": 12,
        "actual_weight": "40.00",
        "performed_on": "2026-12-15"
    },
    "errors": null
}
```

**Constraints**

- Editing is allowed during the day of recording only.
- The trainee, exercise, and execution date do not change.
- Deleting a performance record is not allowed.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 404 | `exercise_log_not_found` | The performance record does not exist. | سجل الأداء غير موجود. |
| 409 | `exercise_log_locked` | The period allowed for editing has ended. | انتهت الفترة المسموح فيها بالتعديل. |

---

### PRF-03 · Performance History

`GET /api/v1/trainees/{id}/exercise-logs/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ❌ | ❌ | Assigned | Own |

**FR:** FR-PRF-03, FR-PRF-04 · **BR:** BR-66, BR-67

**Query parameters:** `exercise_id`, `date_from`, `date_to`, `ordering`, `page`, `page_size`

**Request**

```http
GET /api/v1/trainees/15/exercise-logs/?exercise_id=55
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع سجل الأداء بنجاح.",
    "data": {
        "count": 1,
        "total_pages": 1,
        "current_page": 1,
        "page_size": 20,
        "next": null,
        "previous": null,
        "results": [
            {
                "id": 201,
                "exercise_id": 55,
                "exercise_name": "Bench Press",
                "performed_on": "2026-12-15",
                "target": {"sets": 4, "reps": 12, "weight": "40.00"},
                "actual": {"sets": 4, "reps": 12, "weight": "40.00"}
            }
        ]
    },
    "errors": null
}
```

**Constraints**

- Shows target and actual performance from the exercise of the original version.
- Remains available after the subscription expires.
- The owner and staff have no access to performance logs.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_date_range` | Invalid time period. | الفترة الزمنية غير صالحة. |
| 404 | `trainee_not_found` | The trainee does not exist or is not available. | المشترك غير موجود أو غير متاح. |

---

## 11.9 Access Hours Management

---

### SCH-01 · Create Access Hour

`POST /api/v1/access-hours/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ✅ | ✅ | ❌ | ❌ |

**FR:** FR-SCH-01 · **BR:** BR-69, BR-70, BR-71, BR-72

**Request**

```json
{
    "day_of_week": 5,
    "gender": "MALE",
    "start_time": "08:00:00",
    "end_time": "12:00:00"
}
```

**Response — 201 Created**

```json
{
    "status_code": 201,
    "message": "تمت إضافة فترة الدوام بنجاح.",
    "data": {
        "id": 5,
        "day_of_week": 5,
        "gender": "MALE",
        "start_time": "08:00:00",
        "end_time": "12:00:00",
        "is_active": true
    },
    "errors": null
}
```

**Constraints**

- `day_of_week` ranges from 0 (Monday) to 6.
- Start time is before end time.
- Overlap of active slots is prevented; adjacent slots are allowed.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_day` | Invalid day of the week. | يوم الأسبوع غير صالح. |
| 400 | `invalid_time_range` | Invalid time period. | الفترة الزمنية غير صالحة. |
| 409 | `overlapping_access_hours` | There is an overlap with another access hour slot. | يوجد تداخل مع فترة دوام أخرى. |

---

### SCH-02 · Update Access Hour

`PATCH /api/v1/access-hours/{id}/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ✅ | ✅ | ❌ | ❌ |

**FR:** FR-SCH-02, FR-SCH-03 · **BR:** BR-71, BR-72, BR-74

**Request**

```json
{
    "start_time": "09:00:00",
    "end_time": "13:00:00",
    "is_active": true
}
```

**Alternative Request — Deactivate**

```json
{
    "is_active": false
}
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم تحديث فترة الدوام بنجاح.",
    "data": {
        "id": 5,
        "day_of_week": 5,
        "gender": "MALE",
        "start_time": "09:00:00",
        "end_time": "13:00:00",
        "is_active": true
    },
    "errors": null
}
```

**Constraints**

- Editing, activating, and deactivating the slot are allowed.
- Overlap is re-checked on edit or reactivation.
- Changes are applied immediately.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_time_range` | Invalid time period. | الفترة الزمنية غير صالحة. |
| 404 | `access_hour_not_found` | The access hour slot does not exist. | فترة الدوام غير موجودة. |
| 409 | `overlapping_access_hours` | There is an overlap with another access hour slot. | يوجد تداخل مع فترة دوام أخرى. |

---

### SCH-03 · List Access Hours

`GET /api/v1/access-hours/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ✅ | ✅ | ✅ | Own Gender |

**FR:** FR-SCH-04, FR-SCH-05 · **BR:** BR-69, BR-73, BR-75

**Query parameters:** `day_of_week`, `gender`, `is_active`

**Request**

```http
GET /api/v1/access-hours/?day_of_week=5
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع جدول الدوام بنجاح.",
    "data": [
        {
            "id": 5,
            "day_of_week": 5,
            "gender": "MALE",
            "start_time": "09:00:00",
            "end_time": "13:00:00",
            "is_active": true
        },
        {
            "id": 6,
            "day_of_week": 5,
            "gender": "FEMALE",
            "start_time": "13:00:00",
            "end_time": "17:00:00",
            "is_active": true
        }
    ],
    "errors": null
}
```

**Constraints**

- The example is for a user who sees both genders (Owner · Staff · Coach).
- The trainee sees only the active slots for their gender, and cannot bypass this through query parameters.
- No pagination.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_filter` | Invalid filter parameters. | معاملات التصفية غير صالحة. |

---

## 11.10 Administrative Statistics

---

### STAT-01 · Subscription Statistics

`GET /api/v1/statistics/subscriptions/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ✅ | ❌ | ❌ | ❌ |

**FR:** FR-STAT-01, FR-STAT-06 · **BR:** BR-76, BR-77, BR-78, BR-82

**Query parameters:** `period` = `month` \| `quarter` \| `half_year` \| `year`, plus `year`, `month`, `quarter`, `half`

**Request**

```http
GET /api/v1/statistics/subscriptions/?period=month&year=2026&month=12
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع إحصائيات الاشتراكات بنجاح.",
    "data": {
        "period": "month",
        "start_date": "2026-12-01",
        "end_date": "2026-12-31",
        "total_subscriptions": 150,
        "active": 100,
        "expired": 40,
        "cancelled": 10
    },
    "errors": null
}
```

**Constraints**

- Subscriptions are counted by start date within the period.
- Statuses are distributed according to their state at query execution time.
- Does not include trainees' personal data.

**Errors**

| Status | Error Code | Meaning | API message |
|:---:|---|---|---|
| 400 | `invalid_period` | Invalid time period type. | نوع الفترة الزمنية غير صالح. |
| 400 | `invalid_date_range` | Invalid specified date. | التاريخ المحدد غير صالح. |

---

### STAT-02 · Renewal Statistics

`GET /api/v1/statistics/renewals/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ✅ | ❌ | ❌ | ❌ |

**FR:** FR-STAT-02 · **BR:** BR-76, BR-79, BR-81, BR-82

**Request**

```http
GET /api/v1/statistics/renewals/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع معدل التجديد بنجاح.",
    "data": {
        "eligible_trainees": 120,
        "renewed_trainees": 90,
        "renewal_rate": 75.0
    },
    "errors": null
}
```

**Formula**

```text
Renewal Rate = (Renewed Trainees / Eligible Trainees) × 100
```

**Constraints**

- Eligible: those whose first subscription ended at least one month ago.
- Renewed: those who started a new subscription within one month of that expiry.
- Returns `null` when there is no data, and it is displayed in the UI as `N/A`.

**Errors:** Common errors only.

---

### STAT-03 · Coach Statistics

`GET /api/v1/statistics/coaches/`

| Owner | Staff | Coach | Trainee |
|:---:|:---:|:---:|:---:|
| ✅ | ❌ | ❌ | ❌ |

**FR:** FR-STAT-03, FR-STAT-04, FR-STAT-05 · **BR:** BR-76, BR-80, BR-81, BR-82

**Request**

```http
GET /api/v1/statistics/coaches/
```

**Response — 200 OK**

```json
{
    "status_code": 200,
    "message": "تم استرجاع إحصائيات المدربين بنجاح.",
    "data": {
        "total_coaches": 2,
        "active_coaches": 2,
        "total_assigned_trainees": 15,
        "average_trainees_per_coach": 7.5,
        "coaches": [
            {
                "id": 7,
                "full_name": "خالد علي",
                "phone": "0934567890",
                "gender": "MALE",
                "years_of_experience": 5,
                "specializations": ["كمال الأجسام"],
                "is_active": true,
                "trainees_count": 8,
                "available_slots": 2
            },
            {
                "id": 8,
                "full_name": "محمد أحمد",
                "phone": "0944444444",
                "gender": "MALE",
                "years_of_experience": 3,
                "specializations": ["اللياقة البدنية"],
                "is_active": true,
                "trainees_count": 7,
                "available_slots": 3
            }
        ]
    },
    "errors": null
}
```

**Formula**

```text
Average Trainees = Total Assigned Trainees / Active Coaches
```

**Constraints**

- The average includes active coaches only, and is `null` when there are none.
- Seats reserved during the renewal grace period are counted.
- Does not include trainees' personal details.

**Errors:** Common errors only.
