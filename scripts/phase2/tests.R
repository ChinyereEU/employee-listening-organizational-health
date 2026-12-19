# Executed at the end of run.R. Test synthetic edge cases as well as saved results.
boundary <- protect(data.frame(value=1:5),c(0,9,10,19,20))
stopifnot(identical(boundary$reporting_status,c(rep("Suppressed",2),
  rep("Reportable with caution",2),"Fully reportable")),
  all(is.na(boundary$value[1:2])),all(chart_data(boundary)$value==3:5))
fixture <- function(n) data.frame(employee_id=1:n,department="A",survey_wave="Wave 1")
# Each wave alone is reportable, but subtraction would expose one person.
overlap <- rbind(fixture(21),transform(fixture(20),survey_wave="Wave 2"))
stopifnot(small_components(overlap),!small_components(fixture(20)),
  unsafe_partition(c(25,9,30)),!unsafe_partition(c(0,10,20)))
masked <- protect(data.frame(n=c(21,20,20),score=c(3,4,5)),c(21,20,20),small_components(overlap))
stopifnot(all(is.na(masked$n)),all(is.na(masked$score)),!nrow(chart_data(masked)))
stopifnot(identical(score(matrix(c(3,4,5,NA,3,4,NA,NA),2,byrow=TRUE),3),c(4,NA_real_)),
  nrow(v1)==4071,nrow(m)==3955,employees(m)==2853,
  old$overlap_rows==377,all(metrics$overlap_rows[c(2,3,6:8)]==0),
  all(w1$survey_wave=="Wave 1"),all(w2$survey_wave=="Wave 2"),
  all(seen<=responded_before),sum(seen)==1102,sum(!responded_before)==692,
  all(is.finite(se)),all(similarity$tucker_congruence>.95),
  all(abs(with(subset(rel,measure=="intent_to_stay"),
    spearman_brown-2*mean_interitem_r/(1+mean_interitem_r)))<1e-10))
for(w in waves) {
  z <- rates[rates$wave==w,]
  for(field in c("invited","usable"))
    stopifnot(length(unique(tapply(z[[field]],z$level,sum)))==1)
}
pairs <- merge(subset(d,survey_wave=="Wave 1"),subset(d,survey_wave=="Wave 2"),by="employee_id")
paired <- t.test(pairs$intent_to_stay.y,pairs$intent_to_stay.x,paired=TRUE)
check <- subset(reports,measure=="intent_to_stay" & level=="Overall" & comparison=="Matched change")
stopifnot(nrow(reports)==532,check$n_a==1164,
  max(abs(c(check$lower,check$upper)-paired$conf.int))<1e-10,
  all(reports$favorable_pct>=0 & reports$favorable_pct<=100,na.rm=TRUE),
  file.size(file.path(out,"change.png"))>1000)
files <- list.files(out,pattern="[.]csv$",full.names=TRUE)
stopifnot(length(files)==8)
for(f in files) {
  data <- read.csv(f)
  stopifnot(!any(grepl("EMP[0-9]+",unlist(data))),
            all(data$reporting_status %in% status(c(0,10,20))),
            all(is.na(data[data$reporting_status=="Suppressed",sapply(data,is.numeric),drop=FALSE])))
}
saved <- read.csv(file.path(out,"organizational_scores.csv"))
hidden <- saved$level!="Overall" & saved$measure %in% predictors &
  saved$comparison!="Matched change"
stopifnot(sum(hidden)==360,all(saved$mean_status[hidden]=="Suppressed"),
  all(is.na(saved[hidden,c("estimate","lower","upper")])),
  all(is.finite(saved$estimate[!hidden])),
  all(is.finite(saved$favorable_pct[hidden & saved$comparison %in% waves])))
# Rebuild each grouped fit from training rows only. No EFA scores, scaling,
# imputation, tuning or full-sample coefficient estimates enter prediction.
stopifnot(identical(attr(terms(temporal),"term.labels"),predictors),
          identical(rownames(model.frame(temporal)),rownames(w1)),
          identical(responded_before,w2$employee_id %in% raw$employee_id[raw$survey_wave==waves[1]]),
          sum(responded_before & !seen)==96)
for(j in 2:3) {
  cohort <- if(j==2) v1 else m
  train <- cohort[cohort$employee_id %in% train_ids,]
  test <- cohort[!cohort$employee_id %in% train_ids,]
  stopifnot(!length(intersect(train$employee_id,test$employee_id)),
            nrow(train)==metrics$train_rows[j],nrow(test)==metrics$test_rows[j])
  X <- function(z) cbind(1,as.matrix(z[predictors]))
  residual <- test$intent_to_stay-X(test)%*%qr.solve(X(train),train$intent_to_stay)
  stopifnot(abs(sqrt(mean(residual^2))-metrics$rmse[j])<1e-10)
}
stopifnot(length(intersect(key(v1[-i,]),key(test)))==162)

# Independent covariance expansion for partly overlapping populations.
for(s in names(items)) {
  z <- d[!is.na(d[[s]]),]
  a <- by_id(z[z$survey_wave==waves[1],],s)
  b <- by_id(z[z$survey_wave==waves[2],],s)
  shared <- intersect(names(a),names(b))
  n <- length(a)
  k <- length(b)
  stopifnot(length(shared)>0,length(shared)<min(n,k))
  check <- subset(saved,level=="Overall" & measure==s & comparison=="Population change")
  for(binary in c(FALSE,TRUE)) {
    if(binary) {
      a <- 100*(a>=4)
      b <- 100*(b>=4)
    }
    cross <- sum((a[shared]-mean(a))*(b[shared]-mean(b)))/sqrt(n*(n-1)*k*(k-1))
    variance <- var(a)/n+var(b)/k-2*cross
    critical <- if(binary) qnorm(.975) else qt(.975,min(n,k)-1)
    ci <- mean(b)-mean(a)+c(-1,1)*critical*sqrt(variance)
    actual <- if(binary) c(check$favorable_lower,check$favorable_upper) else c(check$lower,check$upper)
    stopifnot(max(abs(ci-actual))<1e-9)
  }
}

# Test additive reconstruction across releases. Unknowns are score sums by
# department, wave and membership (matched, single-wave or excluded).
history <- read.csv("outputs/department_summary.csv")
units <- read.csv("outputs/business_unit_summary.csv")
stopifnot(all(plot_rows$level=="Overall"),all(plot_rows$mean_status!="Suppressed"),
          all(saved$level %in% names(groups)))
for(s in predictors) {
  valid <- !is.na(d[[s]])
  paired_ids <- names(which(table(d$employee_id[valid])==2))
  cells <- unique(data.frame(dept=d$department,unit=d$business_unit,wave=d$survey_wave,
    kind=ifelse(!valid,"excluded",ifelse(d$employee_id %in% paired_ids,"matched","single"))))
  keep <- cells$kind!="excluded"
  one <- cells$wave==waves[1]
  equations <- rbind(keep & one,keep & !one)
  targets <- NULL
  for(level in c("Department","Business_unit")) for(g in groups[[level]]) {
    leaf <- level=="Department"
    old_table <- if(leaf) history else units
    selected <- member(original,level,g)
    historical <- old_table[member(old_table,level,g),]
    stopifnot(nrow(historical)==1,historical$usable_responses==sum(selected),
              abs(historical[[s]]-mean(original[[s]][selected]))<1e-10)
    block <- if(leaf) cells$dept==g else cells$unit==g
    # Pooled historical total, plus the paired difference scaled by pair count.
    equations <- rbind(equations,block,block*(cells$kind=="matched")*ifelse(one,-1,1))
    a <- block & keep & one
    b <- block & keep & !one
    na <- sum(selected & valid & d$survey_wave==waves[1])
    nb <- sum(selected & valid & d$survey_wave==waves[2])
    targets <- rbind(targets,a,b,b/nb-a/na)
    if(any(block & !keep)) targets <- rbind(targets,block & !keep)
  }
  # Each protected quantity must add an independent constraint.
  rank_of <- function(mat) qr(t(mat))$rank
  base_rank <- rank_of(equations)
  stopifnot(all(apply(targets,1,function(tgt) rank_of(rbind(equations,tgt))>base_rank)))
}
message("Phase 2 checks passed.")
