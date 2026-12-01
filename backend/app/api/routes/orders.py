from fastapi import APIRouter, Depends, Request
from ...core.security import owner
from ...models.admin import OrderInput, RevisionInput, ReasonInput
from ...services.personalization import owned, RuleError
from ...services.orders import create_order, public_order, approve_book, final_allowed, request_book_correction
from ...services.administration import correction
from ...services.providers import PhonePe, capabilities
from ...services.commerce import initiate_payment, verify_payment
from .admin import pdf_url

router = APIRouter(tags=["orders"])


@router.get("/api/orders")
def orders(request: Request, user=Depends(owner)):
    return {"orders": [public_order(o) for o in request.app.state.repo.list("order", user)], "providers": capabilities()}


@router.post("/api/orders")
def order(payload: OrderInput, request: Request, user=Depends(owner)):
    return public_order(create_order(request.app.state.repo, user, payload.model_dump()))


@router.post("/api/orders/{order_id}/approve")
def approve(order_id: str, payload: RevisionInput, request: Request, user=Depends(owner)):
    return public_order(approve_book(request.app.state.repo, owned(request.app.state.repo, order_id, user, "order"), payload.revision))


@router.post("/api/orders/{order_id}/corrections")
def book_correction(order_id: str, payload: ReasonInput, request: Request, user=Depends(owner)):
    return public_order(request_book_correction(request.app.state.repo, owned(request.app.state.repo, order_id, user, "order"), payload.reason))


@router.post("/api/personalizations/{draft_id}/corrections")
def identity_correction(draft_id: str, payload: ReasonInput, request: Request, user=Depends(owner)):
    return correction(request.app.state.repo, owned(request.app.state.repo, draft_id, user, "draft"), payload.reason)


@router.get("/api/orders/{order_id}/pdf")
def pdf(order_id: str, request: Request, final: bool = False, user=Depends(owner)):
    order = owned(request.app.state.repo, order_id, user, "order")
    if final and not final_allowed(order):
        raise RuleError("DOWNLOAD_NOT_READY", "Final download requires payment and both approvals.", 409)
    return pdf_url(request, order, final)


@router.post("/api/orders/{order_id}/pay")
def pay(order_id: str, request: Request, user=Depends(owner)):
    return initiate_payment(request.app.state.repo, owned(request.app.state.repo, order_id, user, "order"), PhonePe())


@router.post("/api/orders/{order_id}/verify-payment")
def verify(order_id: str, request: Request, user=Depends(owner)):
    return public_order(verify_payment(request.app.state.repo, owned(request.app.state.repo, order_id, user, "order"), PhonePe()))
