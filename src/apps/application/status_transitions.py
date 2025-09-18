from src.apps.application.models import ApplicationStatusEnum

# допустимые переходы статусов
ALLOWED_TRANSITIONS = {
    ApplicationStatusEnum.created: [
        ApplicationStatusEnum.sent_for_review,
    ],
    ApplicationStatusEnum.sent_for_review: [
        ApplicationStatusEnum.accepted_for_consideration,
        ApplicationStatusEnum.rework_required,
        ApplicationStatusEnum.rejected,
    ],
    ApplicationStatusEnum.rework_required: [
        ApplicationStatusEnum.sent_for_review,
    ],
    ApplicationStatusEnum.accepted_for_consideration: [
        ApplicationStatusEnum.admitted_to_test,
        ApplicationStatusEnum.rejected,
    ],
    ApplicationStatusEnum.admitted_to_test: [],
    ApplicationStatusEnum.rejected: [],
}
