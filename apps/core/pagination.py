from django.core.paginator import Paginator


def paginate_queryset(
    request,
    queryset,
    per_page=12,
    page_param="page",
):

    paginator = Paginator(
        queryset,
        per_page,
    )

    page_obj = paginator.get_page(
        request.GET.get(page_param)
    )

    page_range = paginator.get_elided_page_range(
        number=page_obj.number,
        on_each_side=1,
        on_ends=1,
    )

    return page_obj, page_range