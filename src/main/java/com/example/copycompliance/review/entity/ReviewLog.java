package com.example.copycompliance.review.entity;

import com.example.copycompliance.common.entity.BaseEntity;
import com.example.copycompliance.copy.entity.Copy;
import com.example.copycompliance.user.entity.User;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

/** 審核紀錄（對應資料表 review_logs） */
@Entity
@Table(name = "review_logs")
public class ReviewLog extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "copy_id")
    private Copy copy;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "reviewer_id")
    private User reviewer;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 10)
    private ReviewAction action;

    @Column(length = 500)
    private String comment;

    protected ReviewLog() {
    }

    public ReviewLog(Copy copy, User reviewer, ReviewAction action, String comment) {
        this.copy = copy;
        this.reviewer = reviewer;
        this.action = action;
        this.comment = comment;
    }

    public Long getId() {
        return id;
    }

    public User getReviewer() {
        return reviewer;
    }

    public ReviewAction getAction() {
        return action;
    }

    public String getComment() {
        return comment;
    }
}
