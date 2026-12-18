# Rows within each wave are unique employees. Pair by ID before differencing.
inv <- pop[pop$eligible & pop$invited,]
inv$usable <- key(inv) %in% key(d)
groups <- list(Overall="All",Business_unit=sort(unique(inv$business_unit)),
               Department=sort(unique(inv$department)))
member <- function(x,level,g) {
  if(level=="Overall") rep(TRUE,nrow(x)) else x[[tolower(level)]]==g
}
participation <- list()
results <- list()
blocked_rates <- small_components(inv[inv$usable,]) || small_components(inv[!inv$usable,])
for(level in names(groups)) for(g in groups[[level]]) for(w in waves) {
  z <- inv[member(inv,level,g) & inv$survey_wave==w,]
  k <- sum(z$usable)
  participation[[length(participation)+1]] <- protect(data.frame(
    level=level,group=g,wave=w,invited=nrow(z),usable=k,response_pct=100*k/nrow(z)),
    k,blocked_rates)
}
rates <- do.call(rbind,participation)
publish(rates,"participation")

# Influence contributions by employee recover the paired covariance for
# partially overlapping wave samples. Disjoint group contrasts use Welch CIs.
by_id <- function(z,s) setNames(z[[s]],z$employee_id)
contrast <- function(a,b) {
  ids <- union(names(a),names(b))
  influence <- function(x) {
    v <- setNames(numeric(length(ids)),ids)
    v[names(x)] <- (x-mean(x))/sqrt(length(x)*(length(x)-1))
    v
  }
  sqrt(sum((influence(b)-influence(a))^2))
}
summary_row <- function(label,a,b=NULL,rest=FALSE) {
  n <- length(a)
  k <- length(b)
  size <- if(is.null(b)) n else min(n,k)
  df <- size-1
  estimate <- mean(a)
  fav <- 100*mean(a>=4)
  se <- sd(a)/sqrt(n)
  if(!is.null(b)) {
    estimate <- mean(b)-estimate
    fav <- 100*mean(b>=4)-fav
    se <- contrast(a,b)
    if(rest && size>=2) {
      v <- c(var(a)/n,var(b)/k)
      if(sum(v)>0) df <- sum(v)^2/sum(v^2/c(n-1,k-1))
    }
  }
  margin <- if(size>=2) qt(.975,df)*se else NA_real_
  # Wilson intervals for a single proportion, employee-aware Wald differences.
  if(is.null(b)) {
    z <- qnorm(.975)
    prob <- fav/100
    center <- (prob+z^2/(2*n))/(1+z^2/n)
    half <- z*sqrt(prob*(1-prob)/n+z^2/(4*n^2))/(1+z^2/n)
    bounds <- 100*c(center-half,center+half)
  } else {
    bounds <- fav+c(-1,1)*qnorm(.975)*100*contrast(a>=4,b>=4)
  }
  data.frame(comparison=label,n_a=n,n_b=if(k) k else NA_integer_,estimate=estimate,
             lower=estimate-margin,upper=estimate+margin,
             favorable_pct=if(is.null(b)) fav else NA_real_,
             favorable_delta_pp=if(is.null(b)) NA_real_ else fav,
             favorable_lower=bounds[1],favorable_upper=bounds[2],threshold_n=size)
}
for(s in names(items)) {
  valid <- d[!is.na(d[[s]]),]
  blocked <- small_components(valid)
  for(level in names(groups)) for(g in groups[[level]]) {
    inside <- member(valid,level,g)
    samples <- lapply(waves,function(w) by_id(valid[inside & valid$survey_wave==w,],s))
    a <- samples[[1]]
    b <- samples[[2]]
    common <- intersect(names(a),names(b))
    rows <- rbind(summary_row(waves[1],a),summary_row(waves[2],b),
      summary_row("Population change",a,b),
      summary_row("Matched change",a[common],b[common]))
    if(level!="Overall") for(j in 1:2) {
      other <- by_id(valid[!inside & valid$survey_wave==waves[j],],s)
      rows <- rbind(rows,summary_row(paste(waves[j],"group minus rest"),other,samples[[j]],rest=TRUE))
    }
    rows <- data.frame(level=level,group=g,measure=s,rows)
    results[[length(results)+1]] <- protect(rows,rows$threshold_n,blocked)
  }
}
reports <- do.call(rbind,results)
reports$threshold_n <- NULL
sensitive <- predictors[vapply(predictors,function(s) {
  removed <- d[is.na(d[[s]]) & !is.na(original[[s]]),]
  unsafe_partition(table(unique(removed[c("department","employee_id")])$department))
},logical(1))]
reports <- guard_history(reports,sensitive)
publish(reports,"organizational_scores")
library(ggplot2)
plot_rows <- chart_data(subset(reports, mean_status!="Suppressed" & level=="Overall" & comparison %in%
                                c("Population change","Matched change")))
plot_rows$measure <- gsub("_"," ",plot_rows$measure)
p <- ggplot(plot_rows,aes(estimate,measure,color=comparison,shape=reporting_status)) +
  geom_vline(xintercept=0,color="grey65") +
  geom_pointrange(aes(xmin=lower,xmax=upper),position=position_dodge(width=.55),orientation="y") +
  guides(color=guide_legend(order=1),shape=guide_legend(order=2)) +
  scale_color_manual(values=c("#006D77","#B84A21")) +
  labs(title="Employee experience and intent to stay",subtitle="Synthetic survey  |  Wave 2 minus Wave 1, with 95% confidence intervals",
       x="Change in mean score (1–5 scale)",y=NULL,color=NULL,shape=NULL) +
  theme_minimal(base_size=12,base_family="Helvetica") + theme(legend.position="bottom",panel.grid.major.y=element_blank())
ragg::agg_png(file.path(out,"change.png"),width=10,height=5,units="in",res=160)
print(p)
invisible(dev.off())
