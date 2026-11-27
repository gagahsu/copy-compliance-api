package com.example.copycompliance.user.repository;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.example.copycompliance.user.entity.User;

public interface UserRepository extends JpaRepository<User, Long> {

    /** 用 email 找使用者（登入用）。找不到時回傳 Optional.empty() */
    Optional<User> findByEmail(String email);
}
