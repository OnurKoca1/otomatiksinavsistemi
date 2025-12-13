-- Üniversite Sınav Programı Veritabanı Şeması

CREATE DATABASE IF NOT EXISTS exam_scheduler CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE exam_scheduler;

-- Kullanıcılar tablosu
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'department_officer', 'instructor', 'student') NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    department_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Fakülteler tablosu
CREATE TABLE IF NOT EXISTS faculties (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Bölümler tablosu
CREATE TABLE IF NOT EXISTS departments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) UNIQUE,
    faculty_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (faculty_id) REFERENCES faculties(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Öğretim Üyeleri tablosu
CREATE TABLE IF NOT EXISTS instructors (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    employee_id VARCHAR(50) UNIQUE,
    title VARCHAR(100),
    department_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dersler tablosu
CREATE TABLE IF NOT EXISTS courses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    instructor_id INT NOT NULL,
    student_count INT NOT NULL DEFAULT 0,
    exam_duration INT NOT NULL DEFAULT 60 COMMENT 'Dakika cinsinden (30, 60, 90, 120)',
    exam_type VARCHAR(50) NOT NULL DEFAULT 'yazılı' COMMENT 'yazılı, uygulama, proje vb.',
    has_exam BOOLEAN DEFAULT TRUE,
    year_level INT COMMENT 'Hangi sınıf dersi: 1, 2, 3, 4 - NULL ise ortak/seçmeli (tüm sınıflar)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (instructor_id) REFERENCES instructors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Ders-Bölüm ilişki tablosu (Bir ders birden fazla bölüme ait olabilir)
CREATE TABLE IF NOT EXISTS course_departments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    course_id INT NOT NULL,
    department_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE,
    UNIQUE KEY unique_course_department (course_id, department_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Derslikler tablosu
CREATE TABLE IF NOT EXISTS classrooms (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    capacity INT NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    location_info TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Özel Durumlar tablosu (Hoca müsaitlik durumları)
CREATE TABLE IF NOT EXISTS special_conditions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    instructor_id INT NOT NULL,
    unavailable_slots JSON COMMENT 'Müsait olmayan gün+saat aralıkları: [{"day": "Monday", "start": "09:00", "end": "12:00"}, ...]',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (instructor_id) REFERENCES instructors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sınav Programı tablosu
CREATE TABLE IF NOT EXISTS exam_schedule (
    id INT PRIMARY KEY AUTO_INCREMENT,
    course_id INT NOT NULL,
    exam_date DATE NOT NULL,
    exam_time TIME NOT NULL,
    end_time TIME NOT NULL,
    classroom_id INT NOT NULL,
    status ENUM('scheduled', 'completed', 'cancelled') DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    FOREIGN KEY (classroom_id) REFERENCES classrooms(id) ON DELETE CASCADE,
    UNIQUE KEY unique_classroom_time (classroom_id, exam_date, exam_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Öğrenci-Ders ilişki tablosu (Çakışma kontrolü için)
CREATE TABLE IF NOT EXISTS student_courses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    course_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    UNIQUE KEY unique_student_course (student_id, course_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Derslik yakınlık bilgisi (Opsiyonel)
CREATE TABLE IF NOT EXISTS classroom_proximity (
    id INT PRIMARY KEY AUTO_INCREMENT,
    classroom1_id INT NOT NULL,
    classroom2_id INT NOT NULL,
    distance_rating INT DEFAULT 1 COMMENT '1-5 arası, 1 en yakın',
    notes TEXT,
    FOREIGN KEY (classroom1_id) REFERENCES classrooms(id) ON DELETE CASCADE,
    FOREIGN KEY (classroom2_id) REFERENCES classrooms(id) ON DELETE CASCADE,
    UNIQUE KEY unique_proximity (classroom1_id, classroom2_id),
    CHECK (classroom1_id != classroom2_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- İndeksler
CREATE INDEX idx_course_instructor ON courses(instructor_id);
CREATE INDEX idx_course_departments_course ON course_departments(course_id);
CREATE INDEX idx_course_departments_department ON course_departments(department_id);
CREATE INDEX idx_exam_schedule_date ON exam_schedule(exam_date);
CREATE INDEX idx_exam_schedule_course ON exam_schedule(course_id);
CREATE INDEX idx_exam_schedule_classroom ON exam_schedule(classroom_id);
CREATE INDEX idx_student_courses_student ON student_courses(student_id);
CREATE INDEX idx_student_courses_course ON student_courses(course_id);





