# Update CovidTimelineCanada datasets #
# Author: Jean-Paul R. Soucy #

# Note: This script assumes the working directory is set to the root directory of the project.
# This is most easily achieved by using the provided CovidTimelineCanada.Rproj in RStudio.

# Rebuild from local inputs. To download Google-maintained inputs first,
# use Covid19CanadaETL::ccodwg_update(sync_google = TRUE) instead.
Covid19CanadaETL::ccodwg_update(sync_google = FALSE)
Covid19CanadaETL::write_update_time()
