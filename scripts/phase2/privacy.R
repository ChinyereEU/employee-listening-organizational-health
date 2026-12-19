# Fixed publication hierarchy only. Never accept interactive cross-cuts here.
status <- function(n) {
  stopifnot(all(is.finite(n)), all(n >= 0))
  ifelse(n < 10, "Suppressed", ifelse(n < 20, "Reportable with caution", "Fully reportable"))
}

# One family covers all waves, levels, contrasts and paired results for a measure.
# If even one disjoint component is small, withhold the entire family.
unsafe_partition <- function(counts) any(counts > 0 & counts < 10)

protect <- function(x, n, blocked = FALSE) {
  stopifnot(length(n) == nrow(x), !anyNA(blocked))
  x$reporting_status <- status(n)
  hide <- n < 10 | blocked
  x$reporting_status[hide] <- "Suppressed"
  x[hide, vapply(x, is.numeric, logical(1))] <- NA_real_
  x
}

publish <- function(x, name) {
  stopifnot(!any(c("employee_id","comment_01","hire_date") %in% names(x)),
            all(c("reporting_status") %in% names(x)), !anyNA(x$reporting_status))
  hidden <- x$reporting_status == "Suppressed"
  stopifnot(all(is.na(x[hidden, vapply(x, is.numeric, logical(1)), drop=FALSE])))
  write.csv(x, file.path(out, paste0(name, ".csv")), row.names=FALSE, na="")
}

chart_data <- function(x) {
  x[x$reporting_status %in% status(c(10,20)), , drop=FALSE]
}

# Stable departments are the leaves of the only permitted hierarchy.
small_components <- function(x) {
  any(vapply(split(x,x$department),function(z) {
    a <- z$employee_id[z$survey_wave==waves[1]]
    b <- z$employee_id[z$survey_wave==waves[2]]
    both <- length(intersect(a,b))
    unsafe_partition(c(length(a)-both,length(b)-both,both))
  },logical(1)))
}

# A historical pooled mean plus both new wave means gives the excluded sum.
# Group-minus-rest differences and overall means can also reconstruct group means.
# Mask the entire hierarchy below overall, including all sibling contrasts.
guard_history <- function(x, sensitive) {
  hide <- x$measure %in% sensitive & x$level!="Overall" &
    x$comparison!="Matched change"
  x$mean_status <- ifelse(hide,"Suppressed",x$reporting_status)
  x[hide,c("estimate","lower","upper")] <- NA_real_
  x
}
