# Only the predeclared TF-IDF test sample feeds the illustrative listening report.
source("scripts/phase2/privacy.R")
library(ggplot2)
out <- "ai/outputs/phase3"
private <- "ai/outputs/private/phase3"
waves <- c("Wave 1","Wave 2")
all_predictions <- read.csv(file.path(private,"predictions.csv"),colClasses="character")
test <- subset(all_predictions,model=="tfidf" & split=="test")
accepted <- subset(test,review=="False")
stopifnot(!anyDuplicated(test[c("employee_id","wave")]),all(accepted$pii==""),
          all(accepted$employee_id!=""),all(test$review %in% c("True","False")))
reference <- read.csv("outputs/phase2/organizational_scores.csv")
reference <- subset(reference,level=="Overall" & comparison %in% waves &
                   mean_status!="Suppressed" & measure!="intent_to_stay")
themes <- unique(reference$measure)
stopifnot(length(themes)==6,nrow(reference)==12)
# Disjoint components of the reporting population must also be large.
partition_risk <- function(x) {
  small_components(data.frame(employee_id=x$employee_id,survey_wave=x$wave,
                              department=rep("Overall",nrow(x))))
}
# Check both positive and complementary cells. Mask the entire family across
# both waves, including changes, when any cell could be recovered by subtraction.
release <- function(rows,blocked=FALSE) {
  counts <- c(rows$count_a,rows$count_b,rows$n_a-rows$count_a,rows$n_b-rows$count_b)
  blocked <- blocked || unsafe_partition(counts)
  # Apply caution to small nonempty event counts and complements as well.
  n <- pmin(rows$n_a,rows$n_b)
  for(v in list(rows$count_a,rows$count_b,rows$n_a-rows$count_a,rows$n_b-rows$count_b))
    n <- pmin(n,ifelse(v>0,v,Inf))
  rows$pct_a <- 100*rows$count_a/rows$n_a
  rows$pct_b <- 100*rows$count_b/rows$n_b
  rows$change_pp <- rows$pct_b-rows$pct_a
  protect(rows,n,blocked)
}
pair <- function(x,label,hit) {
  n <- as.integer(table(factor(x$wave,levels=waves)))
  counts <- as.integer(table(factor(x$wave[hit],levels=waves)))
  data.frame(label=label,n_a=n[1],n_b=n[2],count_a=counts[1],count_b=counts[2])
}
blocked <- any(vapply(list(test,accepted,subset(test,review=="True")),partition_risk,logical(1)))
coverage <- release(pair(test,"review",test$review=="True"),blocked)
sentiment <- do.call(rbind,lapply(c("positive","negative","neutral","mixed"),function(t)
  pair(accepted,t,accepted$predicted_sentiment==t)))
prev <- do.call(rbind,lapply(c(themes,"other"),function(t)
  pair(accepted,t,vapply(strsplit(accepted$predicted_themes,"|",fixed=TRUE),
                         function(x) t %in% x,logical(1)))))
# Only repeat published overall means. No newly computed score subsets or
# employee-level joins with the earlier release.
for(j in 1:2) {
  z <- reference[reference$comparison==waves[j],]
  prev[[paste0("phase2_mean_",c("a","b")[j])]] <- z$estimate[match(prev$label,z$measure)]
}
sentiment <- release(sentiment,blocked)
prev <- release(prev,blocked)


# Small primary cells and small complements suppress sibling margins and deltas.
fixture <- data.frame(label=c("x","y"),n_a=100,n_b=100,count_a=c(9,91),count_b=c(30,70))
stopifnot(all(release(fixture)$reporting_status=="Suppressed"),
          all(is.na(release(fixture)$change_pp)),
          release(fixture[2,])$reporting_status=="Suppressed",
          all(status(c(9,10,19,20))==c("Suppressed",rep("Reportable with caution",2),"Fully reportable")),
          release(data.frame(label="x",n_a=100,n_b=100,count_a=10,count_b=20))$reporting_status==status(10),
          sum(sentiment$count_a)==sum(accepted$wave==waves[1]),
          sum(sentiment$count_b)==sum(accepted$wave==waves[2]),
          all(prev$phase2_mean_a[prev$label!="other"] %in% reference$estimate),
          all(prev$phase2_mean_b[prev$label!="other"] %in% reference$estimate))
# The only quantitative values are duplicates of already released means.
stopifnot(!any(c("employee_id","department","business_unit","text","clean") %in% names(prev)),
          all(prev$phase2_mean_a[prev$label!="other"]==
                reference$estimate[match(themes,reference$measure)]))
coverage$population <- "tfidf_held_out_all"
coverage$label <- "flagged_for_review"
sentiment$population <- prev$population <- "tfidf_held_out_auto_accepted"
coverage$human_verified <- sentiment$human_verified <- prev$human_verified <- "no"
publish(coverage,"review_by_wave")
publish(sentiment,"sentiment_by_wave")
publish(prev,"themes_by_wave")
# Evaluation plots use benchmark aggregates only, no verbatims or personal scores.
metrics <- read.csv(file.path(out,"metrics.csv"))
classes <- read.csv(file.path(out,"class_scores.csv"))
stopifnot(all(metrics$n>=10),all(classes$support>=10),
          all(classes$f1>=0 & classes$f1<=1))
scores <- subset(metrics,scope=="all")
scores <- rbind(transform(scores,task="Themes",f1=theme_macro_f1),
                transform(scores,task="Sentiment",f1=sentiment_macro_f1))
nameset <- c(tfidf="TF-IDF",vectors="Local word vectors")
palette <- c(tfidf="#126760",vectors="#A04823")
style <- theme_minimal(base_size=13,base_family="Helvetica") +
  theme(panel.spacing.x=grid::unit(1.35,"cm"),legend.position="bottom",panel.grid.major.y=element_blank(),plot.title=element_text(face="bold"))
draw <- function(plot,name,height) {
  stopifnot(all(plot$data$split %in% c("test","challenge")),
            !any(names(plot$data) %in% c("employee_id","text","clean","id","predicted_themes","predicted_sentiment")),
            !anyDuplicated(plot$data[c("model","split","task",intersect("label",names(plot$data)))]))
  ragg::agg_png(file.path(out,name),width=10,height=height,units="in",res=160)
  on.exit(dev.off())
  print(plot)
}
p <- ggplot(scores,aes(f1,model,fill=model)) +
  geom_col(width=.57)+geom_text(aes(label=sprintf("%.2f",f1)),hjust=-.2,size=4)+
  facet_grid(task~factor(split,levels=c("test","challenge"),labels=c("Held-out families","Challenge")))+
  scale_x_continuous(limits=c(0,1),expand=c(0,0))+scale_y_discrete(labels=nameset)+
  scale_fill_manual(values=palette,guide="none")+
  labs(title="How well do the models transfer to new language?",
       subtitle="Synthetic comments   /   All predictions, including flagged cases",x="Macro F1",y=NULL)+style
draw(p,"model_comparison.png",5)
z <- subset(classes,task=="theme")
z$label <- gsub("_"," ",z$label)
p <- ggplot(z,aes(f1,label,color=model))+
  geom_point(size=3.4,position=position_dodge(width=.38))+
  facet_wrap(~factor(split,levels=c("test","challenge"),labels=c("Held-out families","Challenge")))+
  scale_x_continuous(limits=c(0,1))+scale_color_manual(values=palette,labels=nameset)+
  labs(title="Theme recognition varies by topic",subtitle="Synthetic comments   /   One score per label, including other",
       x="F1",y=NULL,color=NULL)+style
draw(p,"theme_f1.png",5)
message("Wave reporting, complementary suppression and chart checks passed.")
