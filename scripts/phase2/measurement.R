reliability <- loadings <- list()
for(w in waves) {
  z <- d[d$survey_wave==w,]
  prior <- original[original$survey_wave==w,]
  for(s in names(items)) {
    x <- na.omit(z[items[[s]]])
    stopifnot(nrow(x)>=20)
    k <- ncol(x)
    V <- cov(x)
    r <- mean(cor(x)[lower.tri(V)])
    reliability[[length(reliability)+1]] <- data.frame(wave=w,measure=s,
      historical_n=sum(!is.na(prior[[s]])),scored_n=sum(!is.na(z[[s]])),
      complete_n=nrow(x),raw_alpha=k/(k-1)*(1-sum(diag(V))/sum(V)),
      mean_interitem_r=r,spearman_brown=if(k==2) 2*r/(1+r) else NA_real_)
  }
  # Match factor labels by strongest average absolute loading, orient signs.
  fa <- psych::fa(z[experience],nfactors=6,fm="minres",rotate="oblimin",cor="poly")
  L <- unclass(fa$loadings)
  pick <- sapply(items[predictors],function(cols) which.max(colMeans(abs(L[cols,]))))
  stopifnot(!anyDuplicated(pick))
  L <- L[,pick]
  colnames(L) <- predictors
  for(s in predictors) L[,s] <- L[,s]*sign(mean(L[items[[s]],s]))
  loadings[[w]] <- L
}
rel <- do.call(rbind,reliability)
publish(protect(rel,rel$complete_n),"measurement")
patterns <- do.call(rbind,lapply(waves,function(w) data.frame(wave=w,item=experience,loadings[[w]])))
publish(protect(patterns,rep(min(table(d$survey_wave)),nrow(patterns))),"factor_loadings")
A <- loadings[[1]]
B <- loadings[[2]]
similarity <- data.frame(measure=predictors,
  tucker_congruence=colSums(A*B)/sqrt(colSums(A^2)*colSums(B^2)))
publish(protect(similarity,rep(min(table(d$survey_wave)),6)),"factor_similarity")

# Compare pooled means only when the excluded set is also reportable.
impact <- do.call(rbind,lapply(predictors,function(s) {
  excluded <- employees(d[is.na(d[[s]]),])
  data.frame(measure=s,excluded_employees=excluded,old_mean=mean(original[[s]]),
             new_mean=mean(d[[s]],na.rm=TRUE))
}))
publish(protect(impact,impact$excluded_employees),"scoring_impact")
