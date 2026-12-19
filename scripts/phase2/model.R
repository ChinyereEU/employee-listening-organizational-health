complete_model <- function(x) x[complete.cases(x[c(predictors,"intent_to_stay")]),]
m <- complete_model(d)
v1 <- complete_model(original)
formula6 <- reformulate(predictors,"intent_to_stay")
fit_metrics <- function(train,test,label,fit=lm(formula6,train)) {
  overlap <- test$employee_id %in% train$employee_id
  err <- test$intent_to_stay - predict(fit,test)
  data.frame(design=label,train_rows=nrow(train),test_rows=nrow(test),
    test_employees=employees(test),overlap_rows=sum(overlap),
    rmse=sqrt(mean(err^2)),mae=mean(abs(err)),
    r2=1-sum(err^2)/sum((test$intent_to_stay-mean(test$intent_to_stay))^2))
}
set.seed(123)
i <- sample.int(nrow(v1),floor(.8*nrow(v1)))
old <- fit_metrics(v1[i,],v1[-i,],"Historical row split")
stopifnot(isTRUE(all.equal(c(old$r2,old$rmse,old$mae), read.csv(inputs[3])$value[2:4])))
# Same ID assignment for both scoring rules.
set.seed(123)
ids <- sort(unique(v1$employee_id),method="radix")
train_ids <- sample(ids,floor(.8*length(ids)))
grouped <- function(x,label) {
  in_train <- x$employee_id %in% train_ids
  stopifnot(!length(intersect(x$employee_id[in_train],x$employee_id[!in_train])))
  fit_metrics(x[in_train,],x[!in_train,],label)
}
w1 <- m[m$survey_wave==waves[1],]
w2 <- m[m$survey_wave==waves[2],]
seen <- w2$employee_id %in% w1$employee_id
# Prior participation includes submissions failing usability or model completeness.
responded_before <- w2$employee_id %in% pop$employee_id[pop$survey_wave==waves[1] & pop$responded]
temporal <- lm(formula6,w1)
metrics <- rbind(old,grouped(v1,"Grouped historical scoring"),grouped(m,"Grouped 3 of 4"),
  fit_metrics(w1,w2,"Temporal all",temporal),
  fit_metrics(w1,w2[seen,],"Temporal returning to model",temporal),
  fit_metrics(w1,w2[!seen,],"Temporal unseen by model",temporal),
  fit_metrics(w1,w2[!seen & responded_before,],"Temporal prior respondent excluded from training",temporal),
  fit_metrics(w1,w2[!responded_before,],"Temporal first response",temporal))
for (stat in c("rmse","mae","r2"))
  metrics[[paste0("delta_",stat)]] <- metrics[[stat]] - old[[stat]]
stopifnot(min(metrics$test_employees)>=20)
publish(protect(metrics,metrics$test_employees),"validation")

# Explanatory model uses both waves, independent of the holdout evaluation.
pooled <- lm(update(formula6, . ~ . + survey_wave),m)
se <- sqrt(diag(sandwich::vcovCL(pooled,cluster=m$employee_id,type="HC1",cadjust=TRUE)))
b <- coef(pooled)
margin <- qt(.975,employees(m)-1)*se
inference <- data.frame(term=names(b),estimate=b,ordinary_se=summary(pooled)$coef[,2],
  clustered_se=se,lower=b-margin,upper=b+margin,employees=employees(m),records=nrow(m))
publish(protect(inference,rep(employees(m),length(b))),"wave_adjusted_model")
