package com.example.copycompliance.copy;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.example.copycompliance.common.exception.InvalidStateException;
import com.example.copycompliance.copy.entity.CopyStatus;

/** 狀態機：照 SPEC 第 6 節的表格逐條測試 */
class CopyStatusTest {

    @Test
    @DisplayName("合法的轉換")
    void validTransitions() {
        assertThat(CopyStatus.DRAFT.check()).isEqualTo(CopyStatus.CHECKED);
        assertThat(CopyStatus.CHECKED.newVersion()).isEqualTo(CopyStatus.DRAFT);
        assertThat(CopyStatus.REJECTED.newVersion()).isEqualTo(CopyStatus.DRAFT);
        assertThat(CopyStatus.CHECKED.submit()).isEqualTo(CopyStatus.SUBMITTED);
        assertThat(CopyStatus.SUBMITTED.approve()).isEqualTo(CopyStatus.APPROVED);
        assertThat(CopyStatus.SUBMITTED.reject()).isEqualTo(CopyStatus.REJECTED);
    }

    @Test
    @DisplayName("不合法的轉換丟 InvalidStateException，訊息說明目前狀態")
    void invalidTransitions() {
        assertThatThrownBy(CopyStatus.SUBMITTED::newVersion)
                .isInstanceOf(InvalidStateException.class)
                .hasMessage("文案狀態為 SUBMITTED，無法新增版本");
        assertThatThrownBy(CopyStatus.CHECKED::check).isInstanceOf(InvalidStateException.class);
        assertThatThrownBy(CopyStatus.DRAFT::submit).isInstanceOf(InvalidStateException.class);
        assertThatThrownBy(CopyStatus.APPROVED::reject).isInstanceOf(InvalidStateException.class);
    }
}
