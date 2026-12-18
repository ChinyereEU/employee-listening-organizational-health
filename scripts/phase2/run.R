# Run from repository root using Rscript --vanilla scripts/phase2/run.R
source("scripts/phase2/privacy.R")
out <- "outputs/phase2"
dir.create(out, recursive=TRUE, showWarnings=FALSE)
inputs <- c("data/processed/survey_population.csv","data/processed/survey_responses.csv",
            "outputs/final_model_summary.csv")
# This release was reviewed as a whole. Require a new disclosure review on input changes.
stopifnot(identical(unname(as.character(tools::md5sum(inputs))),
  c("4fa485b9e5adbbe372662419a89a287d","78eddbbb4fe5799f3de43b30e2eeb4bc",
    "84e94a1059bb2ef9ff005ecdc0b962e0")))
pop <- read.csv(inputs[1])
raw <- read.csv(inputs[2])
key <- function(x) paste(x$employee_id,x$survey_wave)
waves <- c("Wave 1","Wave 2")
stopifnot(!anyDuplicated(key(pop)), !anyDuplicated(key(raw)),
          setequal(key(raw),key(pop[pop$responded,])),
          all(!pop$responded | (pop$eligible & pop$invited)),
          setequal(pop$survey_wave,waves),
          !anyNA(pop[c("employee_id","department","business_unit","survey_wave")]),
          nrow(unique(pop[c("employee_id","department")])) == length(unique(pop$employee_id)),
          nrow(unique(pop[c("department","business_unit")])) == length(unique(pop$department)))
for (field in c("business_unit","department"))
  stopifnot(identical(raw[[field]],pop[[field]][match(key(raw),key(pop))]))
scales <- c(engagement="eng",manager_effectiveness="mgr",psychological_safety="psy",
            growth_development="grw",workload_sustainability="wrk",belonging="blg")
predictors <- names(scales)
items <- lapply(scales, function(p) paste0(p,"_0",1:4))
experience <- unlist(items, use.names=FALSE)
items$intent_to_stay <- c("its_01","its_02")
questions <- c(experience,items$intent_to_stay,"ovl_01")
stopifnot(all(unlist(raw[questions]) %in% c(1:5,NA)),
          all(raw$usable_response == (rowSums(!is.na(raw[questions])) >= 22)))
d <- raw[raw$usable_response,]
original <- d
score <- function(x, minimum) {
  y <- rowMeans(x,na.rm=TRUE)
  y[rowSums(!is.na(x)) < minimum] <- NA_real_
  unname(y)
}
for (s in names(items)) {
  x <- d[items[[s]]]
  intent <- s == "intent_to_stay"
  stopifnot(isTRUE(all.equal(d[[s]],score(x,if(intent) 2 else 1))))
  d[[s]] <- score(x,if(intent) 2 else 3)
}
employees <- function(x) length(unique(x$employee_id))
source("scripts/phase2/model.R")
source("scripts/phase2/report.R")
source("scripts/phase2/measurement.R")
writeLines(c(R.version.string, sapply(c("psych","GPArotation","sandwich","ggplot2","ragg"),
  function(p) paste(p,packageVersion(p))), paste(inputs,tools::md5sum(inputs))),
  file.path(out,"environment.txt"))
source("scripts/phase2/tests.R")
